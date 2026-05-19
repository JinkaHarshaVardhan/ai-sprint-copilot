import re

from langchain_core.output_parsers import StrOutputParser


str_output_parser = StrOutputParser()


class MergeOutputParser:

    def parse(self, text: str) -> dict:

        sections = {
            "narrative": "",
            "recommendations": "",
            "refined_answer": "",
        }

        patterns = {
            "narrative": (
                r"NARRATIVE:\s*(.*?)(?=\n[A-Z_]+:|$)"
            ),
            "recommendations": (
                r"RECOMMENDATIONS:\s*"
                r"(.*?)(?=\n[A-Z_]+:|$)"
            ),
            "refined_answer": (
                r"REFINED_ANSWER:\s*"
                r"(.*?)(?=\n[A-Z_]+:|$)"
            ),
        }

        for key, pattern in patterns.items():

            match = re.search(
                pattern,
                text,
                re.DOTALL | re.IGNORECASE
            )

            if match:

                sections[key] = match.group(1).strip()

        if not sections["refined_answer"]:

            sections["refined_answer"] = text.strip()

        return sections


merge_output_parser = MergeOutputParser()
