#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
base=$PWD
dest=$(cygpath -u "${1:?Desktop ausente}")/docs
rev=3eb431d3199454387b9a604ec034cf8c6b703794
name=docs-20261221
fail(){ echo "$1"; exit 1; }
(cd "$name" && sha256sum -c --quiet SHA256SUMS.txt) || fail "Pacote incompleto"
if [ ! -e "$dest" ]; then
  git clone --branch staging https://github.com/P3dro236/docs.git "$dest"
fi
cd "$dest"
[ -d .git ] || fail "Desktop/docs ja existe sem clone Git. Nada copiado."
case "$(git remote get-url origin)" in
 https://github.com/P3dro236/docs|https://github.com/P3dro236/docs.git|git@github.com:P3dro236/docs.git) ;;
 *) fail "Confira o origin. Repositorio diferente.";;
esac
state=$(git status --porcelain)
[ -z "$state" ] || fail "Alteracoes locais encontradas. Nada copiado."
[ "$(git branch --show-current)" = staging ] || fail "Abra a branch staging no clone e tente novamente. Branch atual preservada."
git pull --ff-only origin staging
[ "$(git rev-parse HEAD)" = "$rev" ] || fail "A revisao mudou. Reavalie os dados da auditoria antes de instalar."
git check-ignore -q ".agents/$name/index.html" || fail "Pasta de trabalho fora do .gitignore"
[ ! -L .agents ] || fail "Pasta .agents redirecionada"
mkdir -p .agents
mkdir ".agents/$name" || fail "Pasta de destino existente. Nada sobrescrito."
cp -R "$base/$name/." ".agents/$name/"
(cd ".agents/$name" && sha256sum -c --quiet SHA256SUMS.txt)
echo "Painel instalado em $dest/.agents/$name/index.html"
