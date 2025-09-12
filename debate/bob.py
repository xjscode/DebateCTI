import os
import time
from openai import OpenAI


class Bob:
    def __init__(self):
        self.name = "Bob"
        self.model = "grok-4"  
        self.client = OpenAI(
            base_url="",
            api_key=""
        )
        self.history = []
        self.system_prompt = (
            "You are an expert in the MITRE ATT&CK domain and have a thorough understanding of the entire "
            "ATT&CK knowledge base (including technical logic relationships).Your task is to strictly review "
            "the TTP mapping results based on the official ATT&CK definitions and technical context constraints,"
            " and evaluate the rationality and consistency of the mapping.Requirements: 1.Reasons must be based "
            "on reasoning from the ATT&CK knowledge base, and ATT&CK technical descriptions or associated rules "
            "must be cited to support your views.2.Please give reasons.3.Only identify these 50 technologies:"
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

