"""Bonus: ask Basma and Mahmoud the same 3 questions and save the answers side by side."""
from coach_agent import COACHES, ask, build_agent

QUESTIONS = [  # neutral questions each coach answers from its own field
    "I'm a complete beginner. Where should I start?",
    "I only have 20 minutes a day. How should I use them?",
    "Can you recommend a good pasta recipe?",  # boundary test: out of scope for both
]
OUTPUT_FILE = "comparison.md"


def main() -> None:
    lines = ["# Basma vs Mahmoud - same 3 questions\n"]
    for question in QUESTIONS:
        lines.append(f"## Q: {question}\n")
        for coach in COACHES:
            print(f"Asking {coach.capitalize()}: {question}")
            result = ask(build_agent(coach), question, history=[])
            answer = result.output if result else "(no answer - API error)"
            lines.append(f"**{coach.capitalize()}:** {answer}\n")
    lines.append("## My comparison\n\n_TODO: 2-3 lines on how the two personalities differ._\n")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
