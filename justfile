#!/usr/bin/env -S just --justfile
# Install, update and develop speck from this clone.

set shell := ["bash", "-euo", "pipefail", "-c"]
set script-interpreter := ["bash", "-euo", "pipefail"]
set quiet

cmd := "just"
here := justfile_directory()

# Show this help
[private]
[script]
default:
    cat <<'DOC'
    Install, update and develop speck from this clone.

    USAGE
        {{ cmd }}                            this help
        {{ cmd }} install                    CLI + skills and subagents for Claude Code
        {{ cmd }} install --agent all        CLI + skills for Claude Code and Codex
        {{ cmd }} COMMAND --dry-run          show what would change
        {{ cmd }} --usage COMMAND            arguments and options of one command
    DOC
    just --justfile "{{ justfile() }}" --list --unsorted --list-heading $'\nCOMMANDS\n'

# Install the speck CLI and link the skills, plus the subagents for Claude Code
[arg("dry_run", long="dry-run", short="n", value="true", help="print what would happen, change nothing")]
[arg("agent", long, short, pattern="claude|codex|all|none", help="where to link the skills: claude, codex, all or none")]
[group("install")]
install $agent="claude" $dry_run="false": (install-cli dry_run) (install-skills agent dry_run) (install-agents agent dry_run)

# Install the speck-* commands with uv and put `speck` on PATH
[arg("dry_run", long="dry-run", short="n", value="true", help="print what would happen, change nothing")]
[group("install")]
[script]
install-cli $dry_run="false":
    # WHY from this clone: `git pull` then updates the CLI, the front end and the skills together.
    bin_dir="$(uv tool dir --bin)"
    if [[ $dry_run == true ]]; then
        echo "would run: uv tool install --reinstall {{ here }}"
        echo "would link: $bin_dir/speck -> {{ here }}/bin/speck"
        exit 0
    fi
    command -v just >/dev/null || { echo "just is not installed: brew install just, or uv tool install rust-just" >&2; exit 1; }
    uv tool install --quiet --reinstall "{{ here }}"
    mkdir -p "$bin_dir"
    ln -sfn "{{ here }}/bin/speck" "$bin_dir/speck"
    echo "installed speck-* commands and $bin_dir/speck"
    case ":$PATH:" in *":$bin_dir:"*) ;; *) echo "note: $bin_dir is not on PATH; run: uv tool update-shell" >&2 ;; esac

# Link each skill folder into the agent's personal skills folder
[arg("dry_run", long="dry-run", short="n", value="true", help="print what would happen, change nothing")]
[arg("agent", long, short, pattern="claude|codex|all|none", help="where to link the skills: claude, codex, all or none")]
[group("install")]
[script]
install-skills $agent="claude" $dry_run="false":
    # WHY these folders: Claude Code reads ~/.claude/skills, Codex reads ~/.agents/skills;
    # both follow symlinks, so the links stay current with this clone (docs/install.md).
    targets=()
    [[ $agent == claude || $agent == all ]] && targets+=("$HOME/.claude/skills")
    [[ $agent == codex || $agent == all ]] && targets+=("$HOME/.agents/skills")
    for target in ${targets[@]+"${targets[@]}"}; do
        for skill in "{{ here }}"/skills/*/; do
            name="$(basename "$skill")"
            if [[ $dry_run == true ]]; then echo "would link: $target/$name -> ${skill%/}"; continue; fi
            mkdir -p "$target"
            ln -sfn "${skill%/}" "$target/$name"
            echo "linked $target/$name"
        done
    done
    # WHY a note, not a failure: only speck-review needs EGM (ADR-0011), and the
    # other skills must install and work without it. Skipped on --dry-run because
    # running `claude` creates ~/.claude, and a dry run changes nothing.
    if [[ $dry_run != true && ( $agent == claude || $agent == all ) ]]; then
        "{{ here }}/skills/speck-review/scripts/check-egm.sh" >/dev/null 2>&1 \
            || echo "note: speck-review needs the EGM plugin: claude plugin marketplace add google/elephant-goldfish-model && claude plugin install egm@egm" >&2
    fi

# Link the speck subagents into ~/.claude/agents (Claude Code only)
[arg("dry_run", long="dry-run", short="n", value="true", help="print what would happen, change nothing")]
[arg("agent", long, short, pattern="claude|codex|all|none", help="claude or all links the subagents; codex and none skip them")]
[group("install")]
[script]
install-agents $agent="claude" $dry_run="false":
    # WHY Claude Code only: subagent files are a Claude Code feature; other agents
    # run the same loop from the speck-change skill without them.
    [[ $agent == claude || $agent == all ]] || exit 0
    target="$HOME/.claude/agents"
    for file in "{{ here }}"/agents/*.md; do
        name="$(basename "$file")"
        if [[ $dry_run == true ]]; then echo "would link: $target/$name -> $file"; continue; fi
        mkdir -p "$target"
        ln -sfn "$file" "$target/$name"
        echo "linked $target/$name"
    done

# Copy a built-in template into your personal template folder to edit (never overwrites)
[arg("dry_run", long="dry-run", short="n", value="true", help="print what would happen, change nothing")]
[group("install")]
[script]
personal-template $name="init/coding.md" $dry_run="false":
    # WHY: speck uses a personal copy in place of the built-in one (REQ-CHANGE-006),
    # so starting from the built-in keeps its structure and the spec-link rule.
    dir="${SPECK_TEMPLATES:-${XDG_CONFIG_HOME:-$HOME/.config}/speck/templates}"
    source="{{ here }}/src/speck/templates/$name"
    [[ -f $source ]] || { echo "no built-in template $name" >&2; exit 1; }
    if [[ -e $dir/$name ]]; then echo "exists: $dir/$name"; exit 0; fi
    if [[ $dry_run == true ]]; then echo "would copy: $source -> $dir/$name"; exit 0; fi
    mkdir -p "$(dirname "$dir/$name")"
    cp "$source" "$dir/$name"
    echo "created $dir/$name: edit it; speck init uses it for new repos"

# Pull the latest speck and reinstall
[arg("agent", long, short, pattern="claude|codex|all|none", help="where to link the skills: claude, codex, all or none")]
[group("install")]
update $agent="claude":
    git -C "{{ here }}" pull --ff-only
    just --justfile "{{ justfile() }}" install --agent "$agent"

# Remove the CLI and the skill and agent links that point into this clone (asks first)
[confirm("Uninstall the speck CLI and remove its skill links?")]
[group("install")]
[script]
uninstall:
    bin_dir="$(uv tool dir --bin)"
    uv tool uninstall speck >/dev/null 2>&1 || true
    # WHY only links into this clone: never touch a skill or file the user made.
    for link in "$bin_dir/speck" "$HOME"/.claude/skills/speck-* "$HOME"/.agents/skills/speck-* "$HOME"/.claude/agents/speck-*.md; do
        if [[ -L $link && $(readlink "$link") == "{{ here }}"/* ]]; then rm -- "$link" && echo "removed $link"; fi
    done
    echo "uninstalled"

# Run lint, the type check, the tests and speck's own strict check
[group("develop")]
check:
    uv run ruff format --check src tests
    uv run ruff check src tests
    uv run pyrefly check
    uv run pytest
    uv run speck-check --strict

# Format the code
[group("develop")]
fmt:
    uv run ruff format src tests
    just --justfile "{{ justfile() }}" --fmt --unstable

# Run the built-in tests with a throwaway home and tool folder
[group("meta")]
[script]
selftest:
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    export HOME="$tmp/home" UV_TOOL_DIR="$tmp/tools" UV_TOOL_BIN_DIR="$tmp/bin"
    # WHY: CI runners set XDG_CONFIG_HOME, which would send personal templates outside the temp home (REQ-CHANGE-006)
    export XDG_CONFIG_HOME="$tmp/config"
    unset SPECK_TEMPLATES
    mkdir -p "$HOME"
    j() { just --justfile "{{ justfile() }}" "$@"; }
    preview="$(j install --agent all --dry-run)"
    [[ $preview == *"would link: $HOME/.claude/skills/speck-guide"* ]]
    [[ ! -e $HOME/.claude && ! -e $tmp/bin/speck ]]
    j install --agent all >/dev/null 2>&1
    [[ -x $tmp/bin/speck-check && -L $tmp/bin/speck ]]
    [[ -f $HOME/.claude/skills/speck-guide/SKILL.md && -f $HOME/.agents/skills/speck-design/SKILL.md ]]
    [[ -x $HOME/.claude/skills/speck-review/scripts/check-egm.sh ]]
    [[ -f $HOME/.claude/agents/speck-coder.md && -f $HOME/.claude/agents/speck-reviewer.md ]]
    j personal-template >/dev/null
    [[ -f $XDG_CONFIG_HOME/speck/templates/init/coding.md ]]
    [[ $(j personal-template) == exists:* ]]
    j --yes uninstall >/dev/null
    [[ ! -e $tmp/bin/speck && ! -e $HOME/.claude/skills/speck-guide && ! -e $HOME/.claude/agents/speck-coder.md ]]
    echo "selftest ok"
