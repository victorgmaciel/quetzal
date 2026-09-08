import type { ReactNode } from 'react'
import ReactMarkdown from 'react-markdown'

const SPLIT_RE = /(\[Source \d+\])/g
const MATCH_RE = /^\[Source \d+\]$/

const inlineComponents = {
  p: ({ children }: { children?: ReactNode }) => <>{children}</>,
  ul: ({ children }: { children?: ReactNode }) => <ul className="answer-list">{children}</ul>,
  ol: ({ children }: { children?: ReactNode }) => <ol className="answer-list">{children}</ol>,
}

export function AnswerText({ text }: { text: string }) {
  const segments = text.split(SPLIT_RE).filter((s) => s.length > 0)

  return (
    <div className="answer-text">
      {segments.map((segment, i) =>
        MATCH_RE.test(segment) ? (
          <span key={i} className="citation-badge">
            {segment.slice(1, -1)}
          </span>
        ) : (
          <ReactMarkdown key={i} components={inlineComponents}>
            {segment}
          </ReactMarkdown>
        ),
      )}
    </div>
  )
}
