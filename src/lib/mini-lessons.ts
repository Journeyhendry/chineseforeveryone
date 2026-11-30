// Pelajaran kecil (task 11 stage A): tiap unit HSK 1 dipecah jadi 3–5 pelajaran berisi 3–4 kata.
// Fungsi murni (tanpa akses file) supaya bisa dites; dipakai scripts/build-mini-lessons.ts,
// scripts/check-data.ts dan progress.ts (indeks pelajaran per unit untuk migrasi v1 -> v2).

export const MINI_LESSONS_GENERATED_BY = 'scripts/build-mini-lessons.ts'
export const LESSON_MIN_WORDS = 3
export const LESSON_MAX_WORDS = 4
export const LESSONS_MIN = 3
export const LESSONS_MAX = 5
/** Id pelajaran: `<unitId>-l<n>`, mis. `u01-l1`. */
export const LESSON_ID = /^(u\d{2})-l([1-9])$/

export interface MiniLesson {
  id: string
  unitId: string
  order: number
  words: string[]
  /** true = diubah tangan oleh pemilik; semua pelajaran unit itu tidak dibuat ulang. */
  manual?: boolean
}

export interface MiniLessonsFile {
  version: 1
  generatedBy: string
  lessons: MiniLesson[]
  notes: string[]
}

export interface MiniUnit {
  id: string
  order: number
  words: string[]
}
export interface MiniWord {
  id: string
  hanzi: string
}
export interface MiniVisual {
  wordId: string
  type: string
  pairWordId?: string
}

/** Ukuran pelajaran: sesedikit mungkin pelajaran (3–4 kata, selisih <= 1), yang besar di depan. */
export function lessonSizes(n: number): number[] {
  const k = Math.ceil(n / LESSON_MAX_WORDS)
  if (k < LESSONS_MIN || k > LESSONS_MAX || k * LESSON_MIN_WORDS > n) throw new Error(`unit dengan ${n} kata tidak bisa dipecah jadi ${LESSONS_MIN}-${LESSONS_MAX} pelajaran berisi ${LESSON_MIN_WORDS}-${LESSON_MAX_WORDS} kata`)
  const fours = n - k * LESSON_MIN_WORDS
  return Array.from({ length: k }, (_, i) => (i < fours ? 4 : 3))
}

/** Semua urutan berbeda dari ukuran yang sama, urut dari yang "terbesar di depan". */
function arrangements(sizes: number[]): number[][] {
  const out: number[][] = []
  const walk = (rest: number[], acc: number[]) => {
    if (rest.length === 0) return void out.push(acc)
    for (const s of [...new Set(rest)].sort((a, b) => b - a)) {
      const i = rest.indexOf(s)
      walk([...rest.slice(0, i), ...rest.slice(i + 1)], [...acc, s])
    }
  }
  walk(sizes, [])
  return out
}

const isReduplicated = (h: string) => [...h].length === 2 && h[0] === h[1]
function differsInOneChar(a: string, b: string): boolean {
  const x = [...a]
  const y = [...b]
  if (x.length !== y.length || x.length < 2) return false
  return x.filter((c, i) => c !== y[i]).length === 1
}

/**
 * Pasangan kata dalam satu unit (indeks dalam urutan unit). Aturan sederhana dari data:
 * 1. `pairWordId` di visuals.json (dua arah), bila kedua kata di unit yang sama dan berjarak <= 3;
 * 2. dua kata bertetangga yang beda satu huruf, dan huruf yang beda itu pasangan dari aturan 1 (男朋友/女朋友);
 * 3. lalu dari kiri ke kanan, dua kata bertetangga yang belum berpasangan:
 *    a. sama panjang (>= 2 huruf) dan beda tepat satu huruf (这个/那个, 上班/下班, 男朋友/女朋友);
 *    b. keduanya kata ulang AA (爸爸/妈妈, 哥哥/姐姐);
 *    c. keduanya satu huruf dan bervisual `position` (这/那, 上/下, 前/后).
 * Tiap kata paling banyak satu pasangan, supaya rantai (这个 那个 这些 那些 ...) jadi pasangan-pasangan.
 */
export function findPairs(unitWords: string[], hanzi: Map<string, string>, visuals: Map<string, MiniVisual>): [number, number][] {
  const pos = new Map(unitWords.map((id, i) => [id, i]))
  const taken = new Set<number>()
  const pairs: [number, number][] = []
  for (let i = 0; i < unitWords.length; i++) {
    const partner = visuals.get(unitWords[i])?.pairWordId
    const j = partner === undefined ? undefined : pos.get(partner)
    if (j === undefined || j <= i || j - i > LESSON_MAX_WORDS - 1 || taken.has(i) || taken.has(j)) continue
    pairs.push([i, j])
    taken.add(i).add(j)
  }
  // Huruf lawan dari pairWordId (男/女, 大/小 ...): 男朋友/女朋友 didahulukan dari 小朋友/男朋友.
  const opposite = new Set<string>()
  for (const v of visuals.values()) {
    const a = hanzi.get(v.wordId)
    const b = v.pairWordId === undefined ? undefined : hanzi.get(v.pairWordId)
    if (a && b && [...a].length === 1 && [...b].length === 1) opposite.add(a + b).add(b + a)
  }
  const strong = (a: string, b: string) => differsInOneChar(a, b) && [...a].some((c, k) => c !== [...b][k] && opposite.has(c + [...b][k]))
  const loose = (a: string, b: string, i: number) => {
    const positions = [...a].length === 1 && [...b].length === 1 && visuals.get(unitWords[i])?.type === 'position' && visuals.get(unitWords[i + 1])?.type === 'position'
    return differsInOneChar(a, b) || (isReduplicated(a) && isReduplicated(b)) || positions
  }
  for (const rule of [strong, loose]) {
    for (let i = 0; i + 1 < unitWords.length; i++) {
      if (taken.has(i) || taken.has(i + 1)) continue
      if (rule(hanzi.get(unitWords[i]) ?? '', hanzi.get(unitWords[i + 1]) ?? '', i)) {
        pairs.push([i, i + 1])
        taken.add(i).add(i + 1)
      }
    }
  }
  return pairs.sort((p, q) => p[0] - q[0])
}

/** Pecah satu unit: urutan ukuran yang memisahkan paling sedikit pasangan (seri: yang besar di depan). */
export function splitUnit(unitWords: string[], pairs: [number, number][]): { groups: string[][]; broken: [number, number][] } {
  let best: { sizes: number[]; broken: [number, number][] } | null = null
  for (const sizes of arrangements(lessonSizes(unitWords.length))) {
    const lessonOf: number[] = sizes.flatMap((s, l) => Array<number>(s).fill(l))
    const broken = pairs.filter(([a, b]) => lessonOf[a] !== lessonOf[b])
    if (!best || broken.length < best.broken.length) best = { sizes, broken }
  }
  const groups: string[][] = []
  let at = 0
  for (const s of best!.sizes) {
    groups.push(unitWords.slice(at, at + s))
    at += s
  }
  return { groups, broken: best!.broken }
}

export interface MiniLessonsInput {
  units: MiniUnit[]
  words: MiniWord[]
  visuals: MiniVisual[]
  /** Isi file yang sudah ada (bila ada): unit dengan pelajaran `manual: true` disalin apa adanya. */
  existing?: MiniLessonsFile | null
}

export function buildMiniLessons(input: MiniLessonsInput): { file: MiniLessonsFile; pairsKept: string[] } {
  const hanzi = new Map(input.words.map((w) => [w.id, w.hanzi]))
  const visuals = new Map(input.visuals.map((v) => [v.wordId, v]))
  const manualUnits = new Set((input.existing?.lessons ?? []).filter((l) => l.manual === true).map((l) => l.unitId))
  const lessons: MiniLesson[] = []
  const notes: string[] = []
  const pairsKept: string[] = []
  const label = (unitWords: string[], [a, b]: [number, number]) => `${hanzi.get(unitWords[a])}/${hanzi.get(unitWords[b])}`
  for (const unit of [...input.units].sort((a, b) => a.order - b.order)) {
    if (manualUnits.has(unit.id)) {
      const kept = input.existing!.lessons.filter((l) => l.unitId === unit.id)
      lessons.push(...kept.map(canonicalLesson))
      notes.push(`${unit.id}: diubah tangan (manual), tidak dibuat ulang`)
      continue
    }
    const pairs = findPairs(unit.words, hanzi, visuals)
    const { groups, broken } = splitUnit(unit.words, pairs)
    groups.forEach((words, i) => lessons.push({ id: `${unit.id}-l${i + 1}`, unitId: unit.id, order: i + 1, words }))
    for (const p of pairs) if (!broken.includes(p)) pairsKept.push(`${unit.id} ${label(unit.words, p)}`)
    for (const p of broken) notes.push(`${unit.id}: pasangan ${label(unit.words, p)} terpisah karena aturan 3–4 kata per pelajaran`)
  }
  return { file: { version: 1, generatedBy: MINI_LESSONS_GENERATED_BY, lessons, notes }, pairsKept }
}

/** Urutan kunci tetap supaya hasil selalu sama. */
function canonicalLesson(l: MiniLesson): MiniLesson {
  const out: MiniLesson = { id: l.id, unitId: l.unitId, order: l.order, words: [...l.words] }
  if (l.manual === true) out.manual = true
  return out
}

/** Satu pelajaran per baris, supaya mudah diubah tangan. */
export function formatMiniLessons(file: MiniLessonsFile): string {
  const lines = file.lessons.map((l) => `    ${JSON.stringify(canonicalLesson(l))}`)
  return [
    '{',
    `  "version": ${file.version},`,
    `  "generatedBy": ${JSON.stringify(file.generatedBy)},`,
    `  "lessons": [\n${lines.join(',\n')}\n  ],`,
    `  "notes": ${file.notes.length ? `[\n${file.notes.map((n) => `    ${JSON.stringify(n)}`).join(',\n')}\n  ]` : '[]'}`,
    '}',
    '',
  ].join('\n')
}

/** Cek isi file: semua kata tepat sekali, kata milik unitnya, 3–5 pelajaran per unit, 3–4 kata, id unik & cocok pola. */
export function checkMiniLessons(file: MiniLessonsFile, units: MiniUnit[], wordIds: string[]): string[] {
  const errors: string[] = []
  const unitOf = new Map<string, string>()
  for (const u of units) for (const w of u.words) unitOf.set(w, u.id)
  const seen = new Map<string, string>()
  const ids = new Set<string>()
  const perUnit = new Map<string, MiniLesson[]>()
  for (const l of file.lessons) {
    const at = `mini-lessons ${l.id}`
    const m = LESSON_ID.exec(l.id)
    if (!m) errors.push(`${at}: id does not match <unitId>-l<n>`)
    else if (m[1] !== l.unitId || Number(m[2]) !== l.order) errors.push(`${at}: id does not match unitId ${l.unitId} / order ${l.order}`)
    if (ids.has(l.id)) errors.push(`${at}: duplicate id`)
    ids.add(l.id)
    if (!units.some((u) => u.id === l.unitId)) errors.push(`${at}: unknown unit ${l.unitId}`)
    if (l.words.length < LESSON_MIN_WORDS || l.words.length > LESSON_MAX_WORDS) errors.push(`${at}: ${l.words.length} words (must be ${LESSON_MIN_WORDS}-${LESSON_MAX_WORDS})`)
    for (const w of l.words) {
      if (unitOf.get(w) !== l.unitId) errors.push(`${at}: word ${w} is not in unit ${l.unitId}`)
      if (seen.has(w)) errors.push(`${at}: word ${w} is also in ${seen.get(w)}`)
      seen.set(w, l.id)
    }
    perUnit.set(l.unitId, [...(perUnit.get(l.unitId) ?? []), l])
  }
  for (const u of units) {
    const n = perUnit.get(u.id)?.length ?? 0
    if (n < LESSONS_MIN || n > LESSONS_MAX) errors.push(`mini-lessons ${u.id}: ${n} lessons (must be ${LESSONS_MIN}-${LESSONS_MAX})`)
  }
  for (const w of wordIds) if (!seen.has(w)) errors.push(`mini-lessons: word ${w} is in no lesson`)
  return errors
}

/** unitId -> id pelajaran (urut). */
export type LessonIndex = Readonly<Record<string, readonly string[]>>

export function lessonIndexOf(file: { lessons: readonly { id: string; unitId: string; order: number }[] }): LessonIndex {
  const out: Record<string, string[]> = {}
  for (const l of [...file.lessons].sort((a, b) => a.order - b.order)) (out[l.unitId] ??= []).push(l.id)
  return out
}
