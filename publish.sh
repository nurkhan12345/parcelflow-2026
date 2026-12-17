#!/bin/sh
# Нужны git и GitHub CLI (gh auth login). Запускать один раз.
set -e
git checkout -q main
gh repo create parcelflow --public --source=. --remote=origin
git push -u origin main v1
gh issue create -t "Разделить God-функцию и убрать дублирование" -b "Модели, стратегии, хранилище, сервис"
gh issue create -t "Покрыть логику тестами" -b "pytest и Playwright"
gh issue create -t "Настроить Ruff, pre-commit и метрики" -b "pyproject.toml, hook, README"
for b in refactor/architecture test/coverage chore/quality-gate; do
  git push origin "$b"
  gh pr create --base main --head "$b" --fill
  gh pr merge "$b" --merge
  sleep 3
done
git pull
echo "Готово"
