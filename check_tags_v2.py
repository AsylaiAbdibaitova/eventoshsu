import re

with open(r'c:\Users\Asylai\Desktop\eventOSHSU\templates\events\event_detail.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Regular expression to find all {% ... %} tags, including multi-line ones
tags = re.finditer(r'\{%\s*(.*?)\s*%\}', content, re.DOTALL)

stack = []
for match in tags:
    tag_content = match.group(1).strip()
    # Normalize whitespace
    tag_content = re.sub(r'\s+', ' ', tag_content)
    parts = tag_content.split()
    if not parts: continue
    tag_name = parts[0]
    
    # Get line number
    line_no = content.count('\n', 0, match.start()) + 1
    
    if tag_name in ['if', 'for', 'block', 'with', 'spaceless']:
        stack.append((tag_name, line_no))
        # print(f"PUSH {tag_name} at {line_no}")
    elif tag_name == 'elif' or tag_name == 'else':
        # print(f"STAY {tag_name} at {line_no}")
        pass
    elif tag_name.startswith('end'):
        expected = 'end' + stack[-1][0] if stack else None
        if tag_name == expected:
            popped = stack.pop()
            # print(f"POP {tag_name} at {line_no} (matched {popped[0]} from {popped[1]})")
        else:
            print(f"MISMATCH at line {line_no}: Found {tag_name}, expected {expected}. Current stack: {stack}")
            # Try to recover or just report
            if stack: stack.pop()

print("Final stack:", stack)
