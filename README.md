# aws-switcher

Interactive AWS CLI profile switcher with TUI selector, credential validation, and shell integration.

## Installation

```bash
pip install aws-switcher
```

## Quick Start

```bash
# Interactive profile selector (arrow keys + type to search)
aws-switcher

# Switch directly by name
aws-switcher use staging

# Show current profile and account info
aws-switcher status

# List all profiles (* = current)
aws-switcher list
```

## Shell Integration

Add to your shell rc file for seamless environment variable management:

**Bash** (`~/.bashrc`):
```bash
eval "$(aws-switcher init bash)"
```

**Zsh** (`~/.zshrc`):
```bash
eval "$(aws-switcher init zsh)"
```

This provides:
- Automatic `AWS_PROFILE` env var syncing after every switch
- A prompt hook that syncs profile changes across terminal tabs
- A `__aws_switcher_ps1` (bash) / `__aws_switcher_ps1_segment` (zsh) function for prompt customization

### Prompt Customization

**Bash:**
```bash
PS1='$(__aws_switcher_ps1)'"$PS1"
```

**Zsh:**
```bash
PROMPT='$(__aws_switcher_ps1_segment)'"$PROMPT"
```

This adds `[aws:profile-name]` to your prompt in yellow.

## Commands

| Command | Description |
|---|---|
| `aws-switcher` | Interactive TUI selector |
| `aws-switcher use <name>` | Switch to a profile by name |
| `aws-switcher list` | List all profiles |
| `aws-switcher status` | Show current profile + account info |
| `aws-switcher export` | Print `export AWS_PROFILE=...` for eval |
| `aws-switcher unset` | Clear current profile |
| `aws-switcher init bash\|zsh` | Print shell integration script |

### Options

- `--no-validate` — skip STS credential check after switching
- `--version` — show version
- `--help` — show help

## Without Shell Integration

If you don't set up shell integration, apply the profile to your current shell manually:

```bash
eval "$(aws-switcher export)"
```

## How It Works

1. Profiles are discovered from `~/.aws/credentials` and `~/.aws/config`
2. Selected profile is saved to `~/.aws-switcher/current`
3. Credentials are validated via `sts:GetCallerIdentity`
4. Shell integration reads the state file and sets `AWS_PROFILE`
