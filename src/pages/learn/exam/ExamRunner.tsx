// Menjalankan soal dari bank soal (ujian unit & tes loncat). Soal pilihan memakai QuestionView (sama dengan latihan),
// tebak gambar memakai gambar adegan pelajaran kecil, mini dialog memakai DialogStep pelajaran kecil.
import { useState } from 'react'
import { useT } from '../../../i18n/context'
import type { StepOutcome } from '../../../lib/lesson-flow'
import type { LessonWord, Speaker } from '../../../lib/lessons'
import type { BankQuestion } from '../../../lib/question-bank'
import { toneMark, type Question } from '../../../lib/quiz'
import { useSettings } from '../../../lib/settings-context'
import { LessonBar } from '../parts'
import { QuestionView } from '../QuizRunner'
import { DialogStep, PicturePrompt } from '../lesson/steps'
import '../quiz.css'
import '../lesson/lesson.css'
import './exam.css'

export interface ExamResult {
  correct: number
  total: number
  /** Id soal yang ditanyakan (untuk menghindarinya di ujian berikut). */
  ids: string[]
  /** Soal yang salah, urut kemunculan. */
  missed: BankQuestion[]
  /** Jawaban per soal untuk jadwal ulang (Leitner). */
  answers: { wordId: string; correct: boolean }[]
}

interface Props {
  questions: BankQuestion[]
  words: Map<string, LessonWord>
  speakers: Record<string, Speaker>
  session: string
  exitHref: string
  exitLabel: string
  context: string
  onFinish: (r: ExamResult) => void
}

/** Soal bank -> soal QuestionView (tebak gambar & isian = pilih huruf dari arti, dengan isi soal sendiri). */
function toQuestion(q: BankQuestion, words: Map<string, LessonWord>): Question {
  if (q.kind === 'tone') {
    const syl = words.get(q.wordId)!.syllables[q.syllable ?? 0]
    return { kind: 'tone', wordId: q.wordId, syllable: q.syllable, answer: q.answer, choices: ([1, 2, 3, 4] as const).map((tone) => ({ type: 'tone', tone, text: toneMark(syl, tone) })) }
  }
  const kind = q.kind === 'picture' || q.kind === 'fill' || q.kind === 'dialog' ? 'meaning-hanzi' : q.kind
  return { kind, wordId: q.wordId, answer: q.answer, choices: q.choices.map((wordId) => ({ type: 'word', wordId })) }
}

export function ExamRunner(props: Props) {
  const t = useT()
  const [i, setI] = useState(0)
  const [picked, setPicked] = useState<number | null>(null)
  const [results, setResults] = useState<boolean[]>([])
  const total = props.questions.length
  const q = props.questions[i]
  const last = i + 1 >= total

  const record = (right: boolean) => {
    const all = [...results, right]
    if (last) {
      const qs = props.questions
      props.onFinish({
        correct: all.filter(Boolean).length,
        total,
        ids: qs.map((x) => x.id),
        missed: qs.filter((_, n) => !all[n]),
        answers: qs.map((x, n) => ({ wordId: x.wordId, correct: all[n] })),
      })
      return
    }
    setResults(all)
    setI(i + 1)
    setPicked(null)
  }

  const key = `${props.session}:${i}`
  return (
    <div className="learn-quiz learn-exam">
      <LessonBar
        exitHref={props.exitHref}
        exitLabel={props.exitLabel}
        context={props.context}
        count={t('learn.quiz.count', { n: i + 1, total })}
        value={i + (picked === null ? 0 : 1)}
        max={total}
        barLabel={t('exam.progress')}
      />
      {q.kind === 'dialog' ? (
        <div className="lesson-step" key={key}>
          <DialogStep
            step={{ id: key, retry: false, kind: 'dialog', wordId: q.wordId, prompt: q.dialog!.prompt, choices: q.dialog!.replies, answer: q.answer }}
            speakers={props.speakers}
            last={last}
            onDone={(o: StepOutcome) => record(o === 'right')}
          />
        </div>
      ) : (
        <ChoiceQuestion key={key} focusKey={key} q={q} words={props.words} picked={picked} last={last} onChoose={(c) => picked === null && c >= 0 && c < q.choices.length && setPicked(c)} onNext={() => picked !== null && record(picked === q.answer)} />
      )}
    </div>
  )
}

function ChoiceQuestion({ q, words, picked, last, focusKey, onChoose, onNext }: { q: BankQuestion; words: Map<string, LessonWord>; picked: number | null; last: boolean; focusKey: string; onChoose: (c: number) => void; onNext: () => void }) {
  const t = useT()
  const word = words.get(q.wordId)!
  const prompt = q.kind === 'picture' ? <PicturePrompt word={word} /> : q.kind === 'fill' && q.fill ? <FillPrompt fill={q.fill} /> : undefined
  const title = q.kind === 'picture' ? t('lesson.picture.title') : q.kind === 'fill' ? t('exam.fill.title') : undefined
  return (
    <div className="lesson-step" data-kind={q.kind}>
      <QuestionView
        q={toQuestion(q, words)}
        words={words}
        picked={picked}
        focusKey={focusKey}
        forceFocus
        last={last}
        badge={<span className="badge badge-purple">{t(`exam.kind.${q.kind}`)}</span>}
        title={title}
        prompt={prompt}
        onChoose={onChoose}
        onNext={onNext}
      />
    </div>
  )
}

/** Kalimat isian: huruf + pinyin dengan kotak kosong, lalu terjemahannya. */
function FillPrompt({ fill }: { fill: NonNullable<BankQuestion['fill']> }) {
  const t = useT()
  const { settings } = useSettings()
  const lang = settings.lang
  const [before, after] = fill.hanzi.split('＿＿')
  return (
    <div className="exam-fill">
      <p className="exam-fill-hanzi" lang="zh-CN">
        {before}
        <span className="exam-blank">
          <span className="sr-only">{t('exam.fill.blank')}</span>
        </span>
        {after}
      </p>
      {settings.showPinyin ? (
        <p className="exam-fill-pinyin" lang="zh-Latn-pinyin">
          {fill.pinyin.replace('＿＿', '___')}
        </p>
      ) : null}
      <p className="exam-fill-tr">
        <span className="lesson-picture-label">{t('exam.fill.meaning')}</span> <span lang={lang}>{fill[lang]}</span>
      </p>
    </div>
  )
}
