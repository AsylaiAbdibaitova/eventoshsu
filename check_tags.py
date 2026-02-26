import re

with open(r'c:\Users\Asylai\Desktop\eventOSHSU\templates\events\event_detail.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

stack = []
for i, line in enumerate(lines):
    ln = i + 1
    # Find all tags
    tags = re.findall(r'\{%\s*(.*?)\s*%\}', line)
    for tag_content in tags:
        parts = tag_content.split()
        if not parts: continue
        tag_name = parts[0]
        
        if tag_name == 'if':
            stack.append(('if', ln))
        elif tag_name == 'for':
            stack.append(('for', ln))
        elif tag_name == 'block':
            stack.append(('block', ln))
        elif tag_name == 'endif':
            if not stack or stack[-1][0] != 'if':
                print(f"Error: endif at line {ln} has no matching if. Current stack: {stack}")
            else:
                stack.pop()
        elif tag_name == 'endfor':
            if not stack or stack[-1][0] != 'for':
                print(f"Error: endfor at line {ln} has no matching for. Current stack: {stack}")
            else:
                stack.pop()
        elif tag_name == 'endblock':
            if not stack or stack[-1][0] != 'block':
                print(f"Error: endblock at line {ln} has no matching block. Current stack: {stack}")
            else:
                stack.pop()

print("Final stack:", stack)
