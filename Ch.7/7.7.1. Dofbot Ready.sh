if [ -e "$HOME/dofbot_rl" ]; then
  echo "$HOME/dofbot_rl already exists; inspect it before continuing."
else
  git clone https://github.com/sybaekrinfra/dofbot_rl.git "$HOME/dofbot_rl"
  git -C "$HOME/dofbot_rl" checkout --detach \
    a91e93706738640c2190e28f28e2af5f066aee72
fi

git -C "$HOME/dofbot_rl" remote get-url origin
git -C "$HOME/dofbot_rl" status --short
git -C "$HOME/dofbot_rl" rev-parse HEAD
git -C "$HOME/dofbot_rl" describe --tags --always
