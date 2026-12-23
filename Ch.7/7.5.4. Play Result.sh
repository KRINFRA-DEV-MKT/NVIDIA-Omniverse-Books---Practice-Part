cd $HOME/IsaacLab
./.venv/bin/isaaclab play --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=1 \
  --visualizer kit physics=isaacsim_physx
  