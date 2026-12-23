cd $HOME/IsaacLab
./.venv/bin/isaaclab train --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=64 \
  --max_iterations=10 \
  --seed=42 \
  --visualizer kit physics=isaacsim_physx
  