# Testing conventions

Standing rules for how speck's code is tested. Each one comes from a decision.

### CONV-TEST-001: Drive interactive commands end to end in a real terminal
`status: active` · `check: review`

An interactive command (one that reads keystrokes and redraws the screen, such as
`speck-browse`) SHALL be tested at two levels, in this order:

1. Unit level first. If the UI library ships its own test driver (for example
   Textual's `Pilot`), the tests SHALL use it. Where there is no such driver, the
   key handling and the screen model SHALL be separate pure functions (CONV-CODE-004)
   that tests call directly.
2. End-to-end level, as a runtime check. Whoever changes an interactive command
   SHALL also run the real command once in a separate terminal emulator, sending
   keystrokes and reading the screen. Before the run, confirm the driving tool is
   installed (for `zmx`: `command -v zmx`). If it is missing, say so and tell the
   user how to install it; do not skip the run silently and do not fall back to a
   different method without saying so.

The tool is a working choice, not part of the code: it MAY change, and no source or
test file SHALL depend on it. The current tool is `zmx` (https://zmx.sh, install with
`brew install neurosnap/tap/zmx`). Its recipe is in the `zmx` agent skill; in short:
start an idle session (`zmx run <name> true`), type the command and keys with
`printf '...\r' | zmx send <name>`, read the screen with
`zmx history <name> --screen`, and `zmx kill <name>` when done. If the tool changes,
update this paragraph only.

The end-to-end run is a manual or agent-driven check. It SHALL NOT be a required
part of `pytest`, because it needs a real terminal and the tool installed. A bug found
this way SHALL get a unit-level test that reproduces it, so the end-to-end run is not
the only guard.
Why: a unit test cannot see terminal behaviour (redraw, quitting the editor and
returning to the list, resize). The unit level stays fast and runs in CI; the
end-to-end level catches what only a real terminal shows.
