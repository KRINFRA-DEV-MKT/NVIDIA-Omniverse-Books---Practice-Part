export PATH="$HOME/.local/bin:$PATH"
cd ~/IsaacLab
if [ -e _isaac_sim ]; then
  # Isaac Sim installed from the zip (linked as _isaac_sim): build .venv on its Python.
  export UV_PYTHON="$PWD/_isaac_sim/kit/python/bin/python3"
  export UV_PYTHON_PREFERENCE=only-system
  uv venv --clear --seed .venv
  uv sync --frozen --extra all
else
  # No Isaac Sim yet: install it from pip together with Isaac Lab.
  uv sync --frozen --extra all --extra isaacsim
fi
source .venv/bin/activate
which python
python --version
