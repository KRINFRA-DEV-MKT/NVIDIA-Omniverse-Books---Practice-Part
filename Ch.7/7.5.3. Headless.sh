cd $HOME/IsaacLab
./.venv/bin/isaaclab train --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=1 \
  --max_iterations=1000 \
  --seed=42 \
  physics=isaacsim_physx

cd $HOME/IsaacLab
./.venv/bin/isaaclab train --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=1 \
  --max_iterations=1000 \
  --seed=42 \
  --viz kit \
  physics=isaacsim_physx