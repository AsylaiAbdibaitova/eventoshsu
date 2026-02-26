import re

with open(r'c:\Users\Asylai\Desktop\eventOSHSU\templates\events\event_detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

tags = re.finditer(r'\{%\s*(.*?)\s*%\}', content, re.DOTALL)

stack = []
for match in tags:
    tag_content = match.group(1).strip()
    tag_content = re.sub(r'\s+', ' ', tag_content)
    parts = tag_content.split()
    if not parts: continue
    tag_name = parts[0]
    line_no = content.count('\n', 0, match.start()) + 1
    
    if line_no >= 440 and line_no <= 530:
        print(f"Line {line_no:3}: {tag_name:8} | Stack: {[s[0] for s in stack]}")

    if tag_name in ['if', 'for', 'block', 'with']:
        stack.append((tag_name, line_no))
    elif tag_name == 'endif':
        if not stack or stack[-1][0] != 'if':
            print(f"ERROR at {line_no}: orphaned endif")
        else:
            stack.pop()
    elif tag_name == 'endfor':
        if not stack or stack[-1][0] != 'for':
            print(f"ERROR at {line_no}: orphaned endfor")
        else:
            stack.pop()
    elif tag_name == 'endblock':
        if not stack or stack[-1][0] != 'block':
            print(f"ERROR at {line_no}: orphaned endblock")
        else:
            stack.pop()
