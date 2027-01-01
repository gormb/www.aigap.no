@echo off
@REM Builds blurred loading posters for the Wasm experience iframes: i\x<id>.jpg for every redir row x<id>.
@REM Each LVL/PS scene is loaded once in headless Chrome after the Wasm build and saved as a small JPEG.
@REM Only missing posters are produced: an existing i\x<id>.jpg is never overwritten – delete one to rebuild it.
@REM Standalone last step for now: NOT called by Build_LifeDemandDeath.cmd yet.
@REM Usage: Build_LifeDemandDeath_JpegConstruction.cmd all | --overwrite | x<id> ...
@REM   all          build every missing poster (existing files kept)
@REM   --overwrite  rebuild ALL posters, overwriting existing ones (-f alias)
@REM   x<id> ...    build only the listed missing posters; no arguments prints usage
setlocal
node "%~dp0jpeg_construction.mjs" %*
exit /b %ERRORLEVEL%
