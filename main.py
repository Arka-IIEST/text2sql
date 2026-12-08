from pipeline import analyze, get_results, summarize

MAX_CLARIFY_ROUNDS = 2
EXIT_WORDS = {"exit", "quit", "bye", "q"}

print("Ask a question about customers, orders or payments. Type 'exit' to quit.")

while True:
    q = input("\nYou: ").strip()
    if not q:
        continue
    if q.lower() in EXIT_WORDS:
        print("Bot: Bye!")
        break

    try:
        analysis = analyze(q)
    except Exception as e:
        print(f"\nBot: Sorry, something went wrong while reading your question ({e}).")
        continue

    # not a question about the database -> don't generate SQL at all
    if not analysis.is_data_question:
        print("\nBot: I can only answer questions about customers, orders and payments. Type 'exit' to quit.")
        continue

    # clarification loop
    clarifications = []
    rounds = 0
    while analysis.is_ambiguous and rounds < MAX_CLARIFY_ROUNDS:
        print(f"\nBot: {analysis.clarifying_question}")
        for i, opt in enumerate(analysis.options, 1):
            print(f"  {i}. {opt}")
        reply = input("You: ").strip()
        if reply.isdigit() and 1 <= int(reply) <= len(analysis.options):
            reply = analysis.options[int(reply) - 1]   # let user type "1", "2", ...
        clarifications.append(f"Q: {analysis.clarifying_question} A: {reply}")
        analysis = analyze(q, clarifications)
        rounds += 1

    # SQL -> execute -> answer
    try:
        result, cols, rows = get_results(q, clarifications)
        print(f"\n[SQL]\n{result.sql}")
        if result.assumptions:
            print(f"[Assumptions] {result.assumptions}")
        print(f"\nBot: {summarize(q, cols, rows)}")
    except Exception as e:
        print(f"\nBot: Sorry, I couldn't answer that ({e}).")