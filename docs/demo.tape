# Records docs/demo.gif for the README.  Run from the repo root:
#   brew install vhs && pip install -e . && vhs docs/demo.tape
Output docs/demo.gif

Set Shell "bash"
Set FontSize 16
Set Width 1100
Set Height 640
Set Padding 20
Set TypingSpeed 40ms
Set Theme "Catppuccin Mocha"

Hide
Type "export PS1='$ ' && cd $(mktemp -d) && clear"
Enter
Show

Type "rk init my-kit && cd my-kit"
Sleep 300ms
Enter
Sleep 1.5s

Type "rk generate --check"
Sleep 300ms
Enter
Sleep 1.5s

Type `rk incident --severity sev-2 --service checkout --summary "5xx spike after deploy" --ic Ana --no-slack`
Sleep 300ms
Enter
Sleep 3s

Type "head -12 incidents/INC-*/postmortem.md"
Sleep 300ms
Enter
Sleep 4s
