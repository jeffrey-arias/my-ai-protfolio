const QUESTIONS = [
  "What kind of AI systems has Jeffrey built?",
  "What's Jeffrey's experience with GCP and Vertex AI?",
  "Tell me about the Templi project.",
  "Is Jeffrey available for freelance work?",
];

export function SuggestedQuestions({ onSelect }: { onSelect: (question: string) => void }) {
  return (
    <div className="flex flex-wrap justify-center gap-2 px-4">
      {QUESTIONS.map((question) => (
        <button
          key={question}
          onClick={() => onSelect(question)}
          className="rounded-full border border-zinc-300 px-3.5 py-1.5 text-sm text-zinc-700 transition-colors hover:border-zinc-400 hover:bg-zinc-50 dark:border-zinc-700 dark:text-zinc-300 dark:hover:bg-zinc-900"
        >
          {question}
        </button>
      ))}
    </div>
  );
}

export default SuggestedQuestions;
