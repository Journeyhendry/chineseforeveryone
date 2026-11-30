// Membangun bank soal ujian (task 11 stage C).
//
//   npm run build:question-bank
//
// HSK 1: membaca public/data/hsk1/{index.json,units/*.json} (jalankan `npm run build:lessons` dulu), daftar suara
// public/audio/hsk1/index.json dan adegan public/art/scenes/index.json -> data/hsk1/question-bank.json.
// Tahap 0: data/basics/basics.json + public/audio/basics/manifest.json -> data/basics/question-bank.json.
// Deterministik (id soal stabil, pengecoh dari benih id); aturannya di src/lib/question-bank.ts dan src/lib/basics-bank.ts.
import { writeFileSync } from 'node:fs'
import { buildBasicsBank, checkBasicsBank } from '../src/lib/basics-bank.ts'
import { bankStats, buildQuestionBank, checkQuestionBank, formatQuestionBank } from '../src/lib/question-bank.ts'
import { BASICS_BANK, bankUrl, HSK1_BANK, loadBankInput, loadBasicsBankInput } from './question-bank-input.ts'

const input = loadBankInput()
const bank = buildQuestionBank(input)
const basics = loadBasicsBankInput()
const basicsBank = buildBasicsBank(basics.data, basics.hasAudio)
const errors = [...checkQuestionBank(bank, input), ...checkBasicsBank(basicsBank, basics.hasAudio)]
if (errors.length > 0) {
  for (const e of errors) console.error(`  - ${e}`)
  process.exit(1)
}
writeFileSync(bankUrl(HSK1_BANK), formatQuestionBank(bank))
writeFileSync(bankUrl(BASICS_BANK), formatQuestionBank(basicsBank))

const { perUnit, perKind } = bankStats(bank)
const counts = Object.values(perUnit)
console.log(`HSK 1: ${bank.questions.length} soal, per unit ${Math.min(...counts)}–${Math.max(...counts)} (${Object.entries(perUnit).map(([u, n]) => `${u} ${n}`).join(', ')})`)
console.log(`  jenis: ${Object.entries(perKind).map(([k, n]) => `${k} ${n}`).join(', ')}`)
const parts: Record<string, number> = {}
for (const q of basicsBank.questions) parts[q.part] = (parts[q.part] ?? 0) + 1
console.log(`Tahap 0: ${basicsBank.questions.length} soal (${Object.entries(parts).map(([p, n]) => `${p} ${n}`).join(', ')})`)
console.log(`wrote ${HSK1_BANK} and ${BASICS_BANK}`)
