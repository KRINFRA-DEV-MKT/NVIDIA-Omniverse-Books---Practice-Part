curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv --version
cd ~
if [ -d IsaacLab/.git ]; then
  echo "~/IsaacLab already exists; skipping clone."
else
  git clone https://github.com/isaac-sim/IsaacLab.git --branch v3.1.0
fi
git -C IsaacLab describe --tags --always
