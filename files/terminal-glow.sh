#!/usr/bin/env bash
# ============================================================================
#  terminal-glow.sh (v1.3)
#  Transform a boring black-and-white terminal into something you actually
#  enjoy staring at for 10 hours a day.
#
#  What this installs:
#    - Zsh (shell)
#    - Oh My Zsh (framework)
#    - Powerlevel10k (theme with gorgeous git integration)
#    - zsh-autosuggestions (ghost-text history suggestions as you type)
#    - zsh-syntax-highlighting (live color feedback on commands)
#    - eza (modern ls replacement with colors and icons)
#    - bat (modern cat replacement with syntax highlighting)
#    - fd-find (modern find replacement)
#    - ripgrep (modern grep replacement)
#    - fzf (fuzzy finder for everything)
#    - Custom .zshrc with a hand-tuned aesthetic config
#    - Pre-configured Powerlevel10k prompt (no wizard needed)
#
#  Tested on: Debian 12, Debian 13, Ubuntu 24.04
#
#  Usage:
#    As your normal user with sudo access:
#      bash terminal-glow.sh
#
#    Or with sudo (will configure for the invoking user, not root):
#      sudo bash terminal-glow.sh
# ============================================================================

set -euo pipefail

R='\033[0;31m'   G='\033[0;32m'   Y='\033[0;33m'
B='\033[0;34m'   M='\033[0;35m'   C='\033[0;36m'
W='\033[1;37m'   DIM='\033[2m'    RESET='\033[0m'

if [[ -n "${SUDO_USER:-}" ]]; then
    TARGET_USER="$SUDO_USER"
elif [[ $EUID -eq 0 ]]; then
    TARGET_USER="root"
else
    TARGET_USER="$USER"
fi

TARGET_HOME=$(getent passwd "$TARGET_USER" | cut -d: -f6)
TARGET_GROUP=$(id -gn "$TARGET_USER")

banner() {
    echo ""
    echo -e "${C}  ╔══════════════════════════════════════════════╗${RESET}"
    echo -e "${C}  ║${W}      terminal-glow installer v1.3            ${C}║${RESET}"
    echo -e "${C}  ║${DIM}     making your CLI beautiful since today    ${C}║${RESET}"
    echo -e "${C}  ╚══════════════════════════════════════════════╝${RESET}"
    echo ""
}

info()    { echo -e "  ${C}[i]${RESET} $*"; }
ok()      { echo -e "  ${G}[✓]${RESET} $*"; }
warn()    { echo -e "  ${Y}[!]${RESET} $*"; }
fail()    { echo -e "  ${R}[✗]${RESET} $*"; exit 1; }
step()    { echo -e "\n  ${M}───${RESET} ${W}$*${RESET} ${M}───${RESET}"; }

run_as_user() {
    if [[ $EUID -eq 0 && "$TARGET_USER" != "root" ]]; then
        su - "$TARGET_USER" -s /bin/bash -c "$1"
    else
        bash -c "$1"
    fi
}

banner

info "Target user:  ${W}${TARGET_USER}${RESET}"
info "Home dir:     ${W}${TARGET_HOME}${RESET}"

if [[ $EUID -eq 0 && -z "${SUDO_USER:-}" ]]; then
    warn "Running as root directly. Config will be placed in /root."
    warn "If you want this for a regular user, run:  sudo bash terminal-glow.sh"
    echo ""
    read -rp "  Continue as root? [y/N] " ans
    [[ "${ans,,}" == "y" ]] || exit 0
fi

[[ -d "$TARGET_HOME" ]] || fail "Home directory ${TARGET_HOME} does not exist."

# ── Step 1: System packages ──

step "Installing system packages"

SUDO=""
[[ $EUID -ne 0 ]] && SUDO="sudo"

$SUDO apt-get update -qq

PACKAGES=(zsh git curl bat fd-find ripgrep fzf)

if apt-cache show eza &>/dev/null; then
    PACKAGES+=(eza)
    EZA_FROM_APT=true
else
    EZA_FROM_APT=false
fi

$SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${PACKAGES[@]}"
ok "System packages installed"

if command -v batcat &>/dev/null && ! command -v bat &>/dev/null; then
    $SUDO ln -sf "$(command -v batcat)" /usr/local/bin/bat
    ok "Created 'bat' symlink (was batcat)"
fi
if command -v fdfind &>/dev/null && ! command -v fd &>/dev/null; then
    $SUDO ln -sf "$(command -v fdfind)" /usr/local/bin/fd
    ok "Created 'fd' symlink (was fdfind)"
fi

if [[ "$EZA_FROM_APT" == false ]] && ! command -v eza &>/dev/null; then
    info "eza not in repos, installing from GitHub release..."
    case "$(uname -m)" in
        x86_64)  EZA_TARGET="x86_64-unknown-linux-gnu" ;;
        aarch64) EZA_TARGET="aarch64-unknown-linux-gnu" ;;
        *)       EZA_TARGET="" ;;
    esac
    if [[ -n "$EZA_TARGET" ]] && curl -fsSL "https://github.com/eza-community/eza/releases/latest/download/eza_${EZA_TARGET}.tar.gz" \
        | $SUDO tar xz --no-same-owner -C /usr/local/bin/; then
        ok "eza installed"
    else
        warn "Could not install eza, ls will be used instead"
    fi
fi

# ── Back up the old settings before anything can change them ──

step "Backing up your settings"

STAMP=$(date +%Y%m%d%H%M%S)
for f in .zshrc .p10k.zsh; do
    if [[ -f "${TARGET_HOME}/${f}" ]]; then
        cp -p "${TARGET_HOME}/${f}" "${TARGET_HOME}/${f}.bak.${STAMP}"
        ok "Saved ${f} as ${f}.bak.${STAMP}"
    else
        ok "No old ${f}"
    fi
done

# ── Step 2: Oh My Zsh ──

step "Installing Oh My Zsh"

OMZ_DIR="${TARGET_HOME}/.oh-my-zsh"

if [[ -d "$OMZ_DIR" && -f "$OMZ_DIR/oh-my-zsh.sh" ]]; then
    ok "Oh My Zsh already installed at ${OMZ_DIR}"
else
    [[ -d "$OMZ_DIR" ]] && rm -rf "$OMZ_DIR"

    info "Installing Oh My Zsh for ${TARGET_USER}..."
    run_as_user "export ZSH='${OMZ_DIR}' && export RUNZSH=no && export CHSH=no && export KEEP_ZSHRC=yes && \
        sh -c \"\$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)\" \"\" --unattended"

    if [[ -f "${OMZ_DIR}/oh-my-zsh.sh" ]]; then
        ok "Oh My Zsh installed at ${OMZ_DIR}"
    else
        fail "Oh My Zsh installation failed. ${OMZ_DIR}/oh-my-zsh.sh not found."
    fi
fi

# ── Step 3: Powerlevel10k ──

step "Installing Powerlevel10k theme"

P10K_DIR="${OMZ_DIR}/custom/themes/powerlevel10k"

if [[ -d "$P10K_DIR" && -f "$P10K_DIR/powerlevel10k.zsh-theme" ]]; then
    ok "Powerlevel10k already installed, pulling latest..."
    run_as_user "git -C '${P10K_DIR}' pull -q 2>/dev/null || true"
else
    [[ -d "$P10K_DIR" ]] && rm -rf "$P10K_DIR"
    run_as_user "git clone --depth=1 https://github.com/romkatv/powerlevel10k.git '${P10K_DIR}'"
    if [[ -f "${P10K_DIR}/powerlevel10k.zsh-theme" ]]; then
        ok "Powerlevel10k installed"
    else
        fail "Powerlevel10k clone failed."
    fi
fi

# ── Step 4: Zsh plugins ──

step "Installing Zsh plugins"

CUSTOM_PLUGINS="${OMZ_DIR}/custom/plugins"

install_plugin() {
    local name="$1" repo="$2" dir="${CUSTOM_PLUGINS}/${1}"

    if [[ -d "$dir" && "$(ls -A "$dir" 2>/dev/null)" ]]; then
        ok "${name} already present"
    else
        [[ -d "$dir" ]] && rm -rf "$dir"
        run_as_user "git clone --depth=1 '${repo}' '${dir}'"
        if [[ -d "$dir" && "$(ls -A "$dir" 2>/dev/null)" ]]; then
            ok "${name} installed"
        else
            warn "${name} clone failed. Install manually later."
        fi
    fi
}

install_plugin "zsh-autosuggestions"     "https://github.com/zsh-users/zsh-autosuggestions"
install_plugin "zsh-syntax-highlighting" "https://github.com/zsh-users/zsh-syntax-highlighting"
install_plugin "zsh-completions"         "https://github.com/zsh-users/zsh-completions"

# ── Step 5: Write .zshrc ──

step "Configuring .zshrc"

ZSHRC="${TARGET_HOME}/.zshrc"

cat > "$ZSHRC" << 'ZSHRC_EOF'
# Powerlevel10k instant prompt (keep at the very top)
if [[ -r "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh" ]]; then
  source "${XDG_CACHE_HOME:-$HOME/.cache}/p10k-instant-prompt-${(%):-%n}.zsh"
fi

# ── Oh My Zsh ──
export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME="powerlevel10k/powerlevel10k"

zstyle ':omz:update' mode reminder
zstyle ':omz:update' frequency 14

plugins=(
    git
    sudo
    command-not-found
    colored-man-pages
    zsh-autosuggestions
    zsh-syntax-highlighting   # must stay last
)

# zsh-completions is loaded through fpath, before Oh My Zsh starts
fpath+=${ZSH_CUSTOM:-${ZSH:-~/.oh-my-zsh}/custom}/plugins/zsh-completions/src
source "$ZSH/oh-my-zsh.sh"

# ── Autosuggestions ──
# Subtle gray so suggestions don't compete with what you type
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#636e7b"
ZSH_AUTOSUGGEST_STRATEGY=(history completion)

# ── Syntax highlighting colors ──
typeset -A ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[command]='fg=cyan,bold'
ZSH_HIGHLIGHT_STYLES[builtin]='fg=cyan'
ZSH_HIGHLIGHT_STYLES[alias]='fg=cyan,bold'
ZSH_HIGHLIGHT_STYLES[function]='fg=cyan'
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=red'
ZSH_HIGHLIGHT_STYLES[path]='fg=green,underline'
ZSH_HIGHLIGHT_STYLES[globbing]='fg=magenta'
ZSH_HIGHLIGHT_STYLES[single-quoted-argument]='fg=yellow'
ZSH_HIGHLIGHT_STYLES[double-quoted-argument]='fg=yellow'
ZSH_HIGHLIGHT_STYLES[dollar-quoted-argument]='fg=yellow'
ZSH_HIGHLIGHT_STYLES[comment]='fg=#636e7b'
ZSH_HIGHLIGHT_STYLES[arg0]='fg=cyan,bold'
ZSH_HIGHLIGHT_STYLES[default]='fg=#c0caf5'
ZSH_HIGHLIGHT_STYLES[commandseparator]='fg=magenta'
ZSH_HIGHLIGHT_STYLES[redirection]='fg=magenta'
ZSH_HIGHLIGHT_STYLES[reserved-word]='fg=magenta,bold'
ZSH_HIGHLIGHT_STYLES[single-hyphen-option]='fg=#7aa2f7'
ZSH_HIGHLIGHT_STYLES[double-hyphen-option]='fg=#7aa2f7'

# ── Modern CLI aliases ──

# eza (modern ls)
if command -v eza &>/dev/null; then
    alias ls='eza --icons=auto --group-directories-first'
    alias ll='eza -la --icons=auto --group-directories-first --git --time-style=relative'
    alias lt='eza -la --icons=auto --tree --level=2 --git'
    alias la='eza -a --icons=auto --group-directories-first'
    alias l='eza --icons=auto --group-directories-first'
else
    alias ls='ls --color=auto'
    alias ll='ls -lah --color=auto'
    alias la='ls -a --color=auto'
fi

# bat (modern cat)
if command -v bat &>/dev/null; then
    alias cat='bat --paging=never --style=plain'
    alias catn='bat --paging=never'
    alias catf='bat'
    export MANPAGER="sh -c 'col -bx | bat -l man -p'"
    export MANROFFOPT="-c"
    export BAT_THEME="TwoDark"
fi

# fd and rg keep their own names: their options differ from find and grep,
# so an alias would break commands you copy from other guides

# fzf with Tokyo Night colors
if command -v fzf &>/dev/null; then
    if command -v fd &>/dev/null; then
        export FZF_DEFAULT_COMMAND='fd --type f --hidden --follow --exclude .git'
        export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
        export FZF_ALT_C_COMMAND='fd --type d --hidden --follow --exclude .git'
    fi
    export FZF_DEFAULT_OPTS="
        --height=40% --layout=reverse --border=rounded
        --margin=0,1 --padding=0,1 --info=inline
        --prompt='  ' --pointer='▶' --marker='✓'
        --color=bg+:#2a2e3f,bg:#1a1b26,spinner:#bb9af7,hl:#7aa2f7
        --color=fg:#c0caf5,header:#7aa2f7,info:#e0af68,pointer:#bb9af7
        --color=marker:#9ece6a,fg+:#c0caf5,prompt:#bb9af7,hl+:#7aa2f7
        --color=border:#3b4261
    "
    [[ -f /usr/share/doc/fzf/examples/key-bindings.zsh ]] && source /usr/share/doc/fzf/examples/key-bindings.zsh
    [[ -f /usr/share/doc/fzf/examples/completion.zsh ]] && source /usr/share/doc/fzf/examples/completion.zsh
fi

# ── Directory colors ──

export LS_COLORS="di=1;34:ln=36:so=35:pi=33:ex=1;32:bd=1;33:cd=1;33:su=1;31:sg=1;31:tw=1;34:ow=1;34:*.tar=31:*.gz=31:*.zip=31:*.7z=31:*.deb=31:*.rpm=31:*.jpg=35:*.png=35:*.gif=35:*.svg=35:*.mp3=36:*.mp4=36:*.mkv=36:*.pdf=33:*.doc=33:*.md=37:*.json=37:*.yml=37:*.yaml=37:*.toml=37:*.conf=37:*.log=90:*.bak=90:*.old=90:*.tmp=90"

# ── History ──
HISTSIZE=50000
SAVEHIST=50000
HISTFILE="${HOME}/.zsh_history"
setopt HIST_IGNORE_ALL_DUPS HIST_FIND_NO_DUPS HIST_REDUCE_BLANKS
setopt SHARE_HISTORY HIST_VERIFY

# ── Navigation ──
setopt AUTO_CD AUTO_PUSHD PUSHD_IGNORE_DUPS PUSHD_SILENT

# ── Completion styling ──
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-zA-Z}={A-Za-z}'
zstyle ':completion:*' list-colors "${(s.:.)LS_COLORS}"
zstyle ':completion:*' special-dirs true
zstyle ':completion:*:descriptions' format '%F{yellow}-- %d --%f'
zstyle ':completion:*:messages' format '%F{purple}-- %d --%f'
zstyle ':completion:*:warnings' format '%F{red}-- no matches --%f'

# ── Key bindings ──
# Up and Down already search history for what you typed (Oh My Zsh)
bindkey '^[[3~' delete-char
bindkey '^[[H' beginning-of-line
bindkey '^[[F' end-of-line

# ── Handy aliases ──
alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'
alias mkdir='mkdir -pv'
alias df='df -h'
alias du='du -h'
alias free='free -h'
alias ports='ss -tulnp'
alias myip='curl -s ifconfig.me && echo'
alias reload='exec zsh'
alias cls='clear'

alias diff='diff --color=auto'
alias ip='ip -color=auto'
alias dmesg='dmesg --color=auto'

alias rm='rm -I'
alias cp='cp -iv'
alias mv='mv -iv'

# ── Quick git ──
alias gs='git status -sb'
alias gl='git log --oneline --graph --decorate -20'
alias gd='git diff'
alias gds='git diff --staged'

# ── Load Powerlevel10k config ──
[[ -f ~/.p10k.zsh ]] && source ~/.p10k.zsh
ZSHRC_EOF

ok ".zshrc written"

# ── Step 6: Powerlevel10k config ──

step "Writing Powerlevel10k prompt configuration"

cat > "${TARGET_HOME}/.p10k.zsh" << 'P10K_EOF'
() {
  emulate -L zsh -o extended_glob
  unset -m '(POWERLEVEL9K_*|DEFAULT_USER)~POWERLEVEL9K_GITSTATUS_DIR'

  typeset -g POWERLEVEL9K_MODE='nerdfont-v3'
  typeset -g POWERLEVEL9K_ICON_PADDING=moderate
  typeset -g POWERLEVEL9K_PROMPT_ADD_NEWLINE=true

  typeset -g POWERLEVEL9K_LEFT_PROMPT_ELEMENTS=(os_icon dir vcs newline prompt_char)
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_ELEMENTS=(status command_execution_time background_jobs context virtualenv node_version time newline)

  typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND=76
  typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND=196
  typeset -g POWERLEVEL9K_PROMPT_CHAR_{OK,ERROR}_VIINS_CONTENT_EXPANSION='❯'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_{OK,ERROR}_VICMD_CONTENT_EXPANSION='❮'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_{OK,ERROR}_VIVIS_CONTENT_EXPANSION='V'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_{OK,ERROR}_VIOWR_CONTENT_EXPANSION='▶'
  typeset -g POWERLEVEL9K_PROMPT_CHAR_OVERWRITE_STATE=true
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=''
  typeset -g POWERLEVEL9K_PROMPT_CHAR_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=

  typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND=7
  typeset -g POWERLEVEL9K_OS_ICON_CONTENT_EXPANSION='${P9K_CONTENT}'

  typeset -g POWERLEVEL9K_DIR_FOREGROUND=31
  typeset -g POWERLEVEL9K_SHORTEN_STRATEGY=truncate_to_unique
  typeset -g POWERLEVEL9K_SHORTEN_DELIMITER=
  typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND=103
  typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND=39
  typeset -g POWERLEVEL9K_DIR_ANCHOR_BOLD=true
  typeset -g POWERLEVEL9K_DIR_TRUNCATE_BEFORE_MARKER=false
  typeset -g POWERLEVEL9K_SHORTEN_DIR_LENGTH=1
  typeset -g POWERLEVEL9K_DIR_MAX_LENGTH=60
  typeset -g POWERLEVEL9K_DIR_MIN_COMMAND_COLUMNS=40
  typeset -g POWERLEVEL9K_DIR_MIN_COMMAND_COLUMNS_PCT=50
  typeset -g POWERLEVEL9K_DIR_HYPERLINK=false
  typeset -g POWERLEVEL9K_DIR_SHOW_WRITABLE=v3
  typeset -g POWERLEVEL9K_DIR_NOT_WRITABLE_FOREGROUND=203
  typeset -g POWERLEVEL9K_DIR_CLASSES=()

  typeset -g POWERLEVEL9K_VCS_BRANCH_ICON=' '
  typeset -g POWERLEVEL9K_VCS_UNTRACKED_ICON='?'
  typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND=76
  typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND=178
  typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND=39
  typeset -g POWERLEVEL9K_VCS_CONFLICTED_FOREGROUND=196
  typeset -g POWERLEVEL9K_VCS_LOADING_FOREGROUND=244
  typeset -g POWERLEVEL9K_VCS_MAX_INDEX_SIZE_DIRTY=-1
  typeset -g POWERLEVEL9K_VCS_{STAGED,UNSTAGED,UNTRACKED,CONFLICTED,COMMITS_AHEAD,COMMITS_BEHIND}_MAX_NUM=-1

  # without this line Powerlevel10k ignores the formatter below
  typeset -g POWERLEVEL9K_VCS_DISABLE_GITSTATUS_FORMATTING=true
  typeset -g POWERLEVEL9K_VCS_VISUAL_IDENTIFIER_EXPANSION=
  typeset -g POWERLEVEL9K_VCS_CONTENT_EXPANSION='${$((my_git_formatter(1)))+${my_git_format}}'
  typeset -g POWERLEVEL9K_VCS_LOADING_CONTENT_EXPANSION='${$((my_git_formatter(0)))+${my_git_format}}'

  function my_git_formatter() {
    emulate -L zsh
    if [[ -n $P9K_CONTENT ]]; then
      typeset -g my_git_format=$P9K_CONTENT
      return
    fi
    local clean='%76F' modified='%178F' untracked='%39F' conflicted='%196F' meta='%244F'
    # branch color: green when clean, amber with changes, red on conflicts
    local state=$clean
    (( VCS_STATUS_NUM_STAGED || VCS_STATUS_NUM_UNSTAGED )) && state=$modified
    (( VCS_STATUS_NUM_CONFLICTED )) && state=$conflicted
    (( $1 )) || state=$meta   # still loading
    local res
    if [[ -n $VCS_STATUS_LOCAL_BRANCH ]]; then
      local branch=${(V)VCS_STATUS_LOCAL_BRANCH}
      (( $#branch > 32 )) && branch[13,-13]="…"
      res+="${state} ${branch//\%/%%}"
    elif [[ -n $VCS_STATUS_TAG ]]; then
      local tag=${(V)VCS_STATUS_TAG}
      (( $#tag > 32 )) && tag[13,-13]="…"
      res+="${meta}#${tag//\%/%%}"
    else
      res+="${meta}@${VCS_STATUS_COMMIT[1,8]}"
    fi
    [[ -n ${VCS_STATUS_REMOTE_BRANCH:#$VCS_STATUS_LOCAL_BRANCH} ]] && res+="${meta}:${(V)VCS_STATUS_REMOTE_BRANCH//\%/%%}"
    (( VCS_STATUS_COMMITS_BEHIND )) && res+=" ${clean}⇣${VCS_STATUS_COMMITS_BEHIND}"
    (( VCS_STATUS_COMMITS_AHEAD && !VCS_STATUS_COMMITS_BEHIND )) && res+=" "
    (( VCS_STATUS_COMMITS_AHEAD )) && res+="${clean}⇡${VCS_STATUS_COMMITS_AHEAD}"
    (( VCS_STATUS_STASHES )) && res+=" ${clean}*${VCS_STATUS_STASHES}"
    [[ -n $VCS_STATUS_ACTION ]] && res+=" ${conflicted}${VCS_STATUS_ACTION}"
    (( VCS_STATUS_NUM_CONFLICTED )) && res+=" ${conflicted}~${VCS_STATUS_NUM_CONFLICTED}"
    (( VCS_STATUS_NUM_STAGED )) && res+=" ${modified}+${VCS_STATUS_NUM_STAGED}"
    (( VCS_STATUS_NUM_UNSTAGED )) && res+=" ${modified}!${VCS_STATUS_NUM_UNSTAGED}"
    if (( $1 )); then
      (( VCS_STATUS_NUM_UNTRACKED )) && res+=" ${untracked}?${VCS_STATUS_NUM_UNTRACKED}"
    else
      (( VCS_STATUS_HAS_UNTRACKED )) && res+=" ${untracked}?"
    fi
    typeset -g my_git_format=$res
  }
  functions -M my_git_formatter 2>/dev/null

  typeset -g POWERLEVEL9K_STATUS_EXTENDED_STATES=true
  typeset -g POWERLEVEL9K_STATUS_OK=false
  typeset -g POWERLEVEL9K_STATUS_OK_PIPE=true
  typeset -g POWERLEVEL9K_STATUS_ERROR=true
  typeset -g POWERLEVEL9K_STATUS_ERROR_FOREGROUND=9
  typeset -g POWERLEVEL9K_STATUS_ERROR_VISUAL_IDENTIFIER_EXPANSION='✘'
  typeset -g POWERLEVEL9K_STATUS_ERROR_SIGNAL=true
  typeset -g POWERLEVEL9K_STATUS_ERROR_SIGNAL_FOREGROUND=9
  typeset -g POWERLEVEL9K_STATUS_VERBOSE_SIGNAME=false
  typeset -g POWERLEVEL9K_STATUS_ERROR_SIGNAL_VISUAL_IDENTIFIER_EXPANSION='✘'
  typeset -g POWERLEVEL9K_STATUS_ERROR_PIPE=true
  typeset -g POWERLEVEL9K_STATUS_ERROR_PIPE_FOREGROUND=9
  typeset -g POWERLEVEL9K_STATUS_ERROR_PIPE_VISUAL_IDENTIFIER_EXPANSION='✘'

  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_THRESHOLD=3
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_PRECISION=1
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_FOREGROUND=101
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_FORMAT='d h m s'
  typeset -g POWERLEVEL9K_COMMAND_EXECUTION_TIME_VISUAL_IDENTIFIER_EXPANSION=

  typeset -g POWERLEVEL9K_BACKGROUND_JOBS_FOREGROUND=37
  typeset -g POWERLEVEL9K_BACKGROUND_JOBS_VISUAL_IDENTIFIER_EXPANSION='⚙'

  typeset -g POWERLEVEL9K_CONTEXT_{DEFAULT,SUDO}_CONTENT_EXPANSION=
  typeset -g POWERLEVEL9K_CONTEXT_ROOT_FOREGROUND=178
  typeset -g POWERLEVEL9K_CONTEXT_{REMOTE,REMOTE_SUDO}_CONTENT_EXPANSION='%n@%m'
  typeset -g POWERLEVEL9K_CONTEXT_{REMOTE,REMOTE_SUDO}_FOREGROUND=180
  typeset -g POWERLEVEL9K_CONTEXT_ROOT_TEMPLATE='%n@%m'

  typeset -g POWERLEVEL9K_VIRTUALENV_FOREGROUND=37
  typeset -g POWERLEVEL9K_VIRTUALENV_SHOW_WITH_PYENV=false
  typeset -g POWERLEVEL9K_VIRTUALENV_{LEFT,RIGHT}_DELIMITER=

  typeset -g POWERLEVEL9K_NODE_VERSION_FOREGROUND=70
  typeset -g POWERLEVEL9K_NODE_VERSION_PROJECT_ONLY=true

  typeset -g POWERLEVEL9K_TIME_FOREGROUND=66
  typeset -g POWERLEVEL9K_TIME_FORMAT='%D{%H:%M}'
  typeset -g POWERLEVEL9K_TIME_UPDATE_ON_COMMAND=false

  typeset -g POWERLEVEL9K_LEFT_SUBSEGMENT_SEPARATOR=' '
  typeset -g POWERLEVEL9K_RIGHT_SUBSEGMENT_SEPARATOR=' '
  typeset -g POWERLEVEL9K_LEFT_SEGMENT_SEPARATOR=''
  typeset -g POWERLEVEL9K_RIGHT_SEGMENT_SEPARATOR=''
  typeset -g POWERLEVEL9K_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_FIRST_SEGMENT_START_SYMBOL=''
  typeset -g POWERLEVEL9K_LEFT_PROMPT_FIRST_SEGMENT_START_SYMBOL=''
  typeset -g POWERLEVEL9K_RIGHT_PROMPT_LAST_SEGMENT_END_SYMBOL=''
  typeset -g POWERLEVEL9K_EMPTY_LINE_LEFT_PROMPT_LAST_SEGMENT_END_SYMBOL=

  typeset -g POWERLEVEL9K_BACKGROUND=
  typeset -g POWERLEVEL9K_{LEFT,RIGHT}_{LEFT,RIGHT}_WHITESPACE=
  typeset -g POWERLEVEL9K_{LEFT,RIGHT}_SUBSEGMENT_SEPARATOR=' '

  typeset -g POWERLEVEL9K_TRANSIENT_PROMPT=always
  typeset -g POWERLEVEL9K_INSTANT_PROMPT=verbose
  typeset -g POWERLEVEL9K_TERM_SHELL_INTEGRATION=true

  (( ! $+functions[p10k] )) || p10k reload
}

P10K_EOF

ok "Powerlevel10k config written"

# ── Step 7: Fix ownership ──

step "Fixing file ownership"

chown "${TARGET_USER}:${TARGET_GROUP}" "${TARGET_HOME}/.zshrc"
chown "${TARGET_USER}:${TARGET_GROUP}" "${TARGET_HOME}/.p10k.zsh"
chown -R "${TARGET_USER}:${TARGET_GROUP}" "${OMZ_DIR}"
ok "Ownership set to ${TARGET_USER}:${TARGET_GROUP}"

# ── Step 8: Set Zsh as default shell ──

step "Setting Zsh as default shell"

ZSH_PATH=$(command -v zsh)
CURRENT_SHELL=$(getent passwd "$TARGET_USER" | cut -d: -f7)

if [[ "$CURRENT_SHELL" == "$ZSH_PATH" ]]; then
    ok "Zsh is already the default shell"
else
    if $SUDO chsh -s "$ZSH_PATH" "$TARGET_USER"; then
        ok "Default shell changed to Zsh for ${TARGET_USER}"
    else
        warn "Could not change shell automatically."
        info "Run manually:  chsh -s ${ZSH_PATH} ${TARGET_USER}"
    fi
fi

# ── Step 9: Verify installation ──

step "Verifying installation"

ERRORS=0

verify() {
    local label="$1" path="$2"
    if [[ -e "$path" ]]; then
        ok "${label}"
    else
        warn "${label} - NOT FOUND at ${path}"
        ERRORS=$((ERRORS + 1))
    fi
}

verify "Oh My Zsh core"          "${OMZ_DIR}/oh-my-zsh.sh"
verify "Powerlevel10k theme"     "${OMZ_DIR}/custom/themes/powerlevel10k/powerlevel10k.zsh-theme"
verify "zsh-autosuggestions"     "${OMZ_DIR}/custom/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh"
verify "zsh-syntax-highlighting" "${OMZ_DIR}/custom/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
verify "zsh-completions"         "${OMZ_DIR}/custom/plugins/zsh-completions/zsh-completions.plugin.zsh"
verify ".zshrc"                  "${TARGET_HOME}/.zshrc"
verify ".p10k.zsh"               "${TARGET_HOME}/.p10k.zsh"

if [[ $ERRORS -gt 0 ]]; then
    warn "${ERRORS} component(s) missing. Check the warnings above."
else
    ok "All components verified"
fi

# ── Done ──

echo ""
echo -e "  ${G}╔══════════════════════════════════════════════╗${RESET}"
echo -e "  ${G}║${W}            Installation complete!             ${G}║${RESET}"
echo -e "  ${G}╚══════════════════════════════════════════════╝${RESET}"
echo ""
echo -e "  ${W}What was installed:${RESET}"
echo -e "    ${C}Shell:${RESET}   Zsh + Oh My Zsh"
echo -e "    ${C}Theme:${RESET}   Powerlevel10k (pre-configured)"
echo -e "    ${C}Plugins:${RESET} autosuggestions, syntax-highlighting, completions"
echo -e "    ${C}Tools:${RESET}   eza, bat, fd, ripgrep, fzf"
echo -e "    ${C}User:${RESET}    ${TARGET_USER}"
echo ""
echo -e "  ${Y}IMPORTANT: You must configure your SSH client too!${RESET}"
echo ""
echo -e "  ${W}1.${RESET} Install ${C}JetBrains Mono Nerd Font${RESET} on your ${W}local machine${RESET}"
echo -e "     Download: ${DIM}https://www.nerdfonts.com/font-downloads${RESET}"
echo ""
echo -e "  ${W}2.${RESET} Set it as the font in your SSH client"
echo -e "     Font name: ${C}JetBrainsMono Nerd Font${RESET} or ${C}JetBrainsMono NF${RESET}"
echo ""
echo -e "  ${W}3.${RESET} Log out and back in (or run ${C}zsh${RESET} to try it now)"
echo ""
echo -e "  ${DIM}Tip: If icons look broken, you need the font on your local machine.${RESET}"
echo -e "  ${DIM}Tip: Run 'p10k configure' to re-customize the prompt interactively.${RESET}"
echo ""
