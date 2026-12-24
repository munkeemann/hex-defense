# lines of a Godot run; a script error is shown with the first two places it came from, each error once
/SCRIPT ERROR|^ERROR/ { e = $0; n = 2; next }
n > 0 && /at: |\[[0-9]\]/ { e = e " | " $0; n--; if (n == 0 && !(e in seen)) { seen[e] = 1; gsub(/ +/, " ", e); print e }; next }
/GDScript backtrace|^ +\[[0-9]/ { next }
{ print }
