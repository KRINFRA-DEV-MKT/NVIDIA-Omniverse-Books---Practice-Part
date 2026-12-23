cd $HOME/IsaacLab
./.venv/bin/isaaclab play --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=1 \
  --seed=1001 \
  --visualizer kit physics=isaacsim_physx
  