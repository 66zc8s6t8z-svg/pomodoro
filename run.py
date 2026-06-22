#!/usr/bin/env python3
"""启动番茄钟应用"""

import sys
import os

# 确保包可以被正确导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pomodoro import main

if __name__ == "__main__":
    main()
