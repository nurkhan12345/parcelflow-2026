import shutil
from pathlib import Path

target = Path(".git/hooks/pre-commit")
shutil.copy("hooks/pre-commit", target)
target.chmod(0o755)
print("pre-commit установлен")
