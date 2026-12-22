cd $HOME/IsaacLab
./isaaclab.sh train --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct-v0 \
  --num_envs=1 \
  --max_iterations=1000 \
  --seed=42 \
  physics=physx

cd $HOME/IsaacLab
./isaaclab.sh train --rl_library rsl_rl \
  --task=Isaac-Cartpole-Direct \
  --num_envs=1 \
  --max_iterations=1000 \
  --seed=42 \
  --viz kit \
  physics=isaacsim_physx