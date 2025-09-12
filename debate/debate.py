from alice import Alice
from bob import Bob
from carol import Carol
import os




def conduct_debate(cti_report, user_input1, user_input2, max_rounds ,output_dir):
    alice = Alice()
    bob = Bob()
    carol = Carol()

    print(f"\n{'=' * 40}\nBegin debate ({max_rounds}rounds)\n{'=' * 40}")

    print("\n>>> The 1 round of debates begins. <<<")

    initial_prompt = f"{user_input1}\n\nCTI report:\n{cti_report}"

    response_a = alice.generate_response(initial_prompt)
    response_b = bob.generate_response(initial_prompt)

    round1_alice_path = os.path.join(output_dir, "round1_alice.txt")
    round1_bob_path = os.path.join(output_dir, "round1_bob.txt")

    with open(round1_alice_path, 'w', encoding='utf-8') as f:
        f.write(response_a)
    with open(round1_bob_path, 'w', encoding='utf-8') as f:
        f.write(response_b)

    print(f"\n[Alice]: {response_a}")
    print(f"\n{'=' * 80}")
    print(f"\n[Bob]: {response_b}")

    c_input = f"{user_input2}\n\nAgent Alice:\n{response_a}\n\nAgent Bob:\n{response_b}\n\nCTI report:\n{cti_report}"
    response_c = carol.generate_response(c_input)

    round1_carol_path = os.path.join(output_dir, "round1_carol.txt")
    with open(round1_carol_path, 'w', encoding='utf-8') as f:
        f.write(response_c)

    print(f"\n{'=' * 80}")
    print(f"\n[Carol]: {response_c}")

    for round_num in range(2, max_rounds + 1):
        print(f"\n\n>>> The {round_num} round of debates begins. <<<")

        a_input = f"{user_input2}\n\nAgent Carol:\n{response_c}\n\nAgent Bob:\n{response_b}"
        response_a = alice.generate_response(a_input)
        print(f"\n[Alice]: {response_a}")

        b_input = f"{user_input2}\n\nAgent Carol:\n{response_c}\n\nAgent Alice:\n{response_a}"
        response_b = bob.generate_response(b_input)
        print(f"\n{'=' * 80}")
        print(f"\n[Bob]: {response_b}")

        c_input = f"{user_input2}\n\nAgent Alice:\n{response_a}\n\nAgent Bob:\n{response_b}"
        response_c = carol.generate_response(c_input)
        print(f"\n{'=' * 80}")
        print(f"\n[Carol]: {response_c}")

        round_alice_path = os.path.join(output_dir, f"round{round_num}_alice.txt")
        round_bob_path = os.path.join(output_dir, f"round{round_num}_bob.txt")
        round_carol_path = os.path.join(output_dir, f"round{round_num}_carol.txt")

        with open(round_alice_path, 'w', encoding='utf-8') as f:
            f.write(response_a)
        with open(round_bob_path, 'w', encoding='utf-8') as f:
            f.write(response_b)
        with open(round_carol_path, 'w', encoding='utf-8') as f:
            f.write(response_c)

    print(f"\n{'=' * 40}\nThe debate has concluded.\n{'=' * 40}")

    alice_history = alice.get_history()
    bob_history = bob.get_history()
    carol_history = carol.get_history()
    del alice
    del bob
    del carol

    return {
        "Alice": alice_history,
        "Bob": bob_history,
        "Carol": carol_history
    }


if __name__ == "__main__":

    model_name = "multi-agent debate"
    report_dir = "../result/debate/report/"
    out_dir = "../result/debate/result/"

    user_input1 = "Please analyze the following CTI report, identify attack behaviors, and map them to the MITRE ATT&CK framework's techniques/sub-techniques. For each identified result, place the [technique ID] after the corresponding original text as a note. Each identified result should be on a separate line."

    user_input2 = "The following are the analysis results from other agents, Using the opinion of other agents as additional advice, can you give an updated response"

    os.makedirs(out_dir + model_name, exist_ok=True)

    for cti_name in os.listdir(report_dir):
        if cti_name.endswith(".txt"):
            cti_path = os.path.join(report_dir, cti_name)

            output_dir = os.path.join(out_dir, model_name, cti_name[:-4])
            os.makedirs(output_dir, exist_ok=True)

            output_path = os.path.join(output_dir, "debate_answer.txt")


            with open(cti_path, 'r', encoding='utf-8') as f:
                cti_report = f.read()

            print(f"CTI report: {cti_report}")

            debate_history = conduct_debate(
                cti_report=cti_report,
                user_input1=user_input1,
                user_input2=user_input2,
                max_rounds=5,
                output_dir = output_dir

            )

            output_content = "\nDebate history has been saved.\n"
            for agent, history in debate_history.items():
                output_content += f"\n{agent} History ({len(history)} entries ):\n"
                for msg in history:
                    output_content += f"\n\n{msg['role']}: {msg['content']}\n"
                output_content += f"\n{'=' * 80}\n\n"

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(output_content)

            print(f"All results have been saved to: {output_path}")

