#!/bin/python3
# -*- coding: utf-8 -*-
import os
import subprocess
import sys
from datetime import datetime


def add_commit_push(inputFiles, num):
    if not inputFiles:
        print(f"push {num}: 没有文件需要提交,跳过")
        return
    now = datetime.now()
    # Git add
    result = subprocess.run(["git", "add"] + inputFiles)
    if result.returncode != 0:
        print(f"*x*x*x*git add失败 (push {num}), 退出码: {result.returncode}")
        return
    date = now.strftime("%Y-%m")
    # Git commit
    result = subprocess.run(["git", "commit", "-m", f"esjzone backup {date} |push {num}"])
    if result.returncode != 0:
        print(f"*x*x*x*git commit失败 (push {num}), 退出码: {result.returncode}")
        return

    # Git push
    result = subprocess.run(["git", "push", "origin", "main"])
    if result.returncode != 0:
        print(f"*x*x*x*git push失败 (push {num}), 退出码: {result.returncode}")


def get_files():
    try:
        subprocess.run(['git', 'config', '--global', 'core.quotepath', 'false'], check=True)
        subprocess.run(['git', 'config', 'core.quotepath', 'false'], check=True)
        # 使用git命令获取未跟踪文件列表
        result = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'],
                                capture_output=True, text=True, check=True)
        # 将结果按行分割成列表
        untracked_files = [f for f in result.stdout.strip().split('\n') if f]
        result2 = subprocess.run(['git', 'diff', '--name-only', '--diff-filter=d'],
                                 capture_output=True, text=True, check=True)

        # 将结果按行分割成列表
        unstaged_files2 = [f for f in result2.stdout.strip().split('\n') if f]
        return untracked_files + unstaged_files2
    except subprocess.CalledProcessError as e:
        print(f"*x*x*x*获取文件列表失败: {e}")
        return []


files = get_files()
if not files:
    print("没有需要处理的文件")
    sys.exit(0)

for file_to_pack in files:
    if not os.path.exists(file_to_pack):
        print(f"*x*x*x*文件不存在,跳过: {file_to_pack}")
        continue
    file_size = os.path.getsize(file_to_pack)
    if file_size > 50 * 1024 * 1024:
        file_dir = os.path.dirname(file_to_pack) or "."
        file_name = os.path.basename(file_to_pack)
        result = subprocess.run(['7z', 'a', '-v40m', f"{file_name}.7z", file_name], text=True, cwd=file_dir)
        if result.returncode != 0:
            print(f"*x*x*x*7z压缩失败: {file_to_pack}, 退出码: {result.returncode}")

files = get_files()
max_batch_size = 1 * 1024 * 1024 * 1024  # 1GB
files_cache = []
files_size = 0
push_count = 0
for file_to_add in files:
    if not os.path.exists(file_to_add):
        print(f"*x*x*x*文件不存在,跳过: {file_to_add}")
        continue
    if os.path.getsize(file_to_add) > 50 * 1024 * 1024:
        continue
    files_size += os.path.getsize(file_to_add)
    files_cache.append(file_to_add)
    if len(files_cache) >= 255 or files_size > max_batch_size:
        add_commit_push(files_cache, push_count)
        files_cache = []
        files_size = 0
        push_count += 1
add_commit_push(files_cache, push_count)
