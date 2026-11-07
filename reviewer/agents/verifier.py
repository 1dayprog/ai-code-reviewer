"""
  Verifier Agent: перепроверяет замечания других агентов (режим full).

  Принимает:
       numbered_code (код с нумерацией "1: ...") и findings (список замечаний в формате CONTRACT.md).
  Возвращает:
  - настоящие проблемы с verified=True;
  - сомнительные оставить с verified=False;
  - явно ложные убрать из списка.
"""


def verifier_agent(numbered_code: str, findings: list[dict]) -> list[dict]:
   
    verified_findings = []
    
    code_lines = {}
    for line in numbered_code.splitlines():
        if ":" in line:
            parts = line.split(":", 1)
            if parts[0].strip().isdigit():
                code_lines[int(parts[0].strip())] = parts[1]
                
    for finding in findings:
        new_finding = dict(finding)
        
        line_num = new_finding.get("line")
        issue_type = new_finding.get("type", "").lower()
        message = new_finding.get("message", "").lower()
        
        is_verified = False
        keep_finding = False
        

        if line_num is not None and line_num not in code_lines:
            new_finding["verified"] = False
            new_finding["verifier_comment"] = f"Строка {line_num} не найдена в предоставленном коде."
            verified_findings.append(new_finding)
            continue

        if "undefined" in issue_type or "not defined" in message:
            var_name = new_finding.get("variable")
            if var_name and var_name in numbered_code:
                is_verified = False
                keep_finding = False
            else:
                is_verified = True
                keep_finding = True
                
        
        elif "style" in issue_type or "naming" in issue_type:
            is_verified = False
            keep_finding = True
            
        
        else:
            is_verified = True
            keep_finding = True
       
        if keep_finding:
            new_finding["verified"] = is_verified
            verified_findings.append(new_finding)
            
    return verified_findings
