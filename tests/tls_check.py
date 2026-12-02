"""Builds the CA bundle and reports its size. Run: python -m tests.tls_check"""
from agent.config import CONFIG
from agent.llm import get_llm


def main() -> None:
    llm = get_llm()
    print("endpoint:", llm.endpoint, "| model:", llm.primary)
    print("tls:", llm.tls_note, "|", llm.verify)
    if isinstance(llm.verify, str):
        text = open(llm.verify, encoding="ascii", errors="ignore").read()
        print("certs in bundle:", text.count("BEGIN CERTIFICATE"))


if __name__ == "__main__":
    main()
