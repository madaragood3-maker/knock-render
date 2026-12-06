@echo off
npx remotion render src/index.ts Final out/shadowless.mp4 --props=projects/shadowless/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
pause
