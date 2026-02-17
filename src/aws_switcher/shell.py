def get_init_script(shell: str) -> str:
    """Return the shell init script for the given shell type."""
    if shell == "bash":
        return _BASH_INIT_SCRIPT
    elif shell == "zsh":
        return _ZSH_INIT_SCRIPT
    else:
        raise ValueError("Unsupported shell: {}".format(shell))


_BASH_INIT_SCRIPT = r'''
# aws-switcher shell integration for bash
# Add to ~/.bashrc: eval "$(aws-switcher init bash)"

aws-switcher() {
    export _AWS_SWITCHER_SHELL_WRAPPER=1
    command aws-switcher "$@"
    local exit_code=$?
    eval "$(command aws-switcher export)"
    return $exit_code
}

__aws_switcher_prompt_hook() {
    local state_file="${AWS_SWITCHER_STATE_DIR:-$HOME/.aws-switcher}/current"
    if [[ -f "$state_file" ]]; then
        local profile
        profile=$(<"$state_file")
        if [[ -n "$profile" ]]; then
            export AWS_PROFILE="$profile"
        fi
    else
        unset AWS_PROFILE 2>/dev/null
    fi
}

if [[ ! "$PROMPT_COMMAND" == *"__aws_switcher_prompt_hook"* ]]; then
    PROMPT_COMMAND="__aws_switcher_prompt_hook;${PROMPT_COMMAND:-}"
fi

__aws_switcher_ps1() {
    if [[ -n "$AWS_PROFILE" ]]; then
        echo "[aws:${AWS_PROFILE}] "
    fi
}
'''

_ZSH_INIT_SCRIPT = r'''
# aws-switcher shell integration for zsh
# Add to ~/.zshrc: eval "$(aws-switcher init zsh)"

aws-switcher() {
    export _AWS_SWITCHER_SHELL_WRAPPER=1
    command aws-switcher "$@"
    local exit_code=$?
    eval "$(command aws-switcher export)"
    return $exit_code
}

__aws_switcher_precmd() {
    local state_file="${AWS_SWITCHER_STATE_DIR:-$HOME/.aws-switcher}/current"
    if [[ -f "$state_file" ]]; then
        local profile
        profile=$(<"$state_file")
        if [[ -n "$profile" ]]; then
            export AWS_PROFILE="$profile"
        fi
    else
        unset AWS_PROFILE 2>/dev/null
    fi
}

if (( ! ${precmd_functions[(Ie)__aws_switcher_precmd]} )); then
    precmd_functions+=(__aws_switcher_precmd)
fi

__aws_switcher_ps1_segment() {
    if [[ -n "$AWS_PROFILE" ]]; then
        echo -n "%F{yellow}[aws:${AWS_PROFILE}]%f "
    fi
}
'''
