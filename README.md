# Escape the context

A browser puzzle game. Zeo is stuck in an office that is not real. Pick prompts to lead Zeo to the ringing phone. Zeo misreads them in eight fixed ways.

It is written in [Blood](https://blood-lang.org), compiled to WebAssembly, with a thin layer of JavaScript for the screen, the sounds and the saved progress.

```sh
./scripts/setup.sh    # install the pinned Blood compiler into .toolchain/
./scripts/test.sh     # type check, lint, and all tests with the proof of every level
./scripts/build.sh    # write the site to dist/
python3 -m http.server -d dist 8080    # play it at http://localhost:8080
```

The build also needs LLVM's `wasm-ld`. It comes with Rust, or with `brew install lld`.

## Where things are

- `engine/`: the rules, the levels and the solver. They use no chance and no clock. To make a level easier, change the level, never a rule.
- `web/`: everything that the player sees and hears. `names.blood` has the names and the footer, `words.blood` the texts of prompts and replies, `office.blood` the rooms.
- `web/public/`: the JavaScript, the styles and the files that the browser loads as they are.
- `art/` and `tools/`: the pictures and the scripts that pack them. After a change run `uv run tools/bake_art.py`. After a new font run `scripts/fonts.sh`.
- `engine/proof_tests.blood` holds a winning path for each level. It is not part of the site.

## Publishing

`dist/` is committed, because Cloudflare cannot compile Blood. Run `./scripts/build.sh` and commit `dist/` with every change. `wrangler.jsonc` says what to publish.

Licenses and authors are in `CREDITS.md`.
