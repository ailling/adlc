# Not a script to run: `task setup:terminal` prints this, and eval puts it in your terminal. A task cannot do it,
# because it cannot see what you type. It works in zsh and in bash, and stops when the terminal is closed.
adlc_record() { # <exit code> <command>
  # no run yet, or its work log is in git already: write nothing
  adlc_run="$(git -C "$adlc_root" config adlc.run 2>/dev/null)" || return 0
  [ -d "$adlc_root/work-log/$adlc_run" ] || return 0
  [ -z "$(git -C "$adlc_root" ls-files "work-log/$adlc_run" 2>/dev/null)" ] || return 0
  printf '# %s, in %s, exit code %s\n%s\n\n' "$(date '+%F %T')" "${PWD##*/}" "$1" "$2" >> "$adlc_root/work-log/$adlc_run/commands-by-hand.txt"
}
if [ -n "${ZSH_VERSION:-}" ]; then
  adlc_before() { adlc_command="$1"; }
  adlc_after() { local code=$?; [ -z "${adlc_command:-}" ] || adlc_record "$code" "$adlc_command"; adlc_command=""; }
  autoload -Uz add-zsh-hook; add-zsh-hook preexec adlc_before; add-zsh-hook precmd adlc_after
elif [ -n "${BASH_VERSION:-}" ]; then
  HISTCONTROL=ignorespace  # many Linux systems leave a repeated command out of the history, and then it would be missing here
  adlc_last="$(HISTTIMEFORMAT='' history 1)"
  adlc_after() {
    local code=$? now; now="$(HISTTIMEFORMAT='' history 1)"
    [ "$now" = "$adlc_last" ] || adlc_record "$code" "$(printf '%s\n' "$now" | sed '1s/^ *[0-9]*[* ] //')"
    adlc_last="$now"
  }
  case "${PROMPT_COMMAND:-}" in *adlc_after*) ;; *) PROMPT_COMMAND="adlc_after${PROMPT_COMMAND:+; $PROMPT_COMMAND}" ;; esac
fi
