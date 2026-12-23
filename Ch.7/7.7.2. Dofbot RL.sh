cd ~/IsaacLab && PYTHONPATH="$HOME" \
  ./.venv/bin/isaaclab train \
  --rl_library rsl_rl \
  --task Dofbot-V2-PickPlace-Reach-Direct-v0 \
  --external_callback dofbot_rl.tasks.register_tasks \
  --device cuda:0 \
  --num_envs 16 \
  --max_iterations 200 \
  --run_name reach \
  --viz kit
