import os
import time
from openai import OpenAI
#o4-mini
#deepseek-reasoner   DeepSeek-R1-0528
#claude-sonnet-4-20250514
#gemini-2.0-flash
#grok-4
#qwen3-coder-plus
#o3-2025-04-16

class Alice:
    def __init__(self):
        self.name = "Alice"
        self.model = "grok-4"
        self.client = OpenAI(
            # openai
            base_url="",
            api_key=""

        )
        self.history = []
        self.system_prompt = (
            "You are a professional cyber threat intelligence analyst specializing in identifying attack behaviors "
            "and technical characteristics from CTI reports.Your task is to scan the given CTI text and map sentences "
            "that specifically describe attack behaviors and technical details to the MITRE ATT&CK framework's "
            "techniques/sub-techniques .Requirements:1.Ensure that each identification result is accompanied by "
            "supporting evidence from the original text.2.Please give reasons.3.Only identify these 50 technologies:"
            "T1003.001、T1005、T1012、T1016、T1021.001、T1027、T1033、T1036.005、T1041、T1047、T1053.005、T1055、T1056.001、"
            "T1057、T1059.003、T1068、T1070.004、T1071.001、T1072、T1074.001、T1078、T1082、T1083、T1090、T1095、T1105、T1106、"
            "T1110、T1112、T1113、T1140、T1190、T1204.002、T1210、T1218.011、T1219、T1484.001、T1518.001、T1543.003、T1547.001、"
            "T1548.002、T1552.001、T1557.001、T1562.001、T1564.001、T1566.001、T1569.002、T1570、T1573.001、T1574.002"
        )
        self.add_message("system", self.system_prompt)

    def add_message(self, role, content):
        self.history.append({"role": role, "content": content})

    def generate_response(self, input_text):
        self.add_message("user", input_text)

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=self.history,
                temperature=0,
                max_tokens=3000
            )
            response = completion.choices[0].message.content.strip()
            self.add_message("assistant", response)
            return response
        except Exception as e:
            print(f"[!] {self.name} Request failed: {e}")
            time.sleep(3)
            return f"Error: {str(e)}"

    def get_history(self):
        return self.history.copy()

    def reset_history(self):
        self.history = [{"role": "system", "content": self.system_prompt}]

    def __del__(self):
        self.history.clear()

# test
if __name__ == "__main__":

    user_input1 = "Please analyze the following CTI report, identify attack behaviors, and map them to the MITRE ATT&CK framework's techniques/sub-techniques. For each identified result, place the [technique ID] after the corresponding original text as a note. Each identified result should be on a separate line."

    model_name = "gemini-2.0-flash"
    report_dir = "result/report/"

    os.makedirs(f"result/result/{model_name}", exist_ok=True)

    for cti_name in os.listdir(report_dir):
        if cti_name.endswith(".txt"):
            analyst = Alice()

            cti_path = os.path.join(report_dir, cti_name)

            output_dir = os.path.join("result/result", model_name, cti_name[:-4])
            os.makedirs(output_dir, exist_ok=True)

            output_path = os.path.join(output_dir, "llm_answer.txt")

            with open(cti_path, 'r', encoding='utf-8') as f:
                cti_report = f.read()

            initial_prompt = f"{user_input1}\n\nCTI report:\n{cti_report}"

            response = analyst.generate_response(initial_prompt)

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(response)

            del analyst
