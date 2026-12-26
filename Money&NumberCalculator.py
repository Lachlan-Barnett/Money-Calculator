import subprocess
import sys

subprocess.Popen(['start', 'cmd', '/k', 'python MoneyCalculator.py'], shell=True)
subprocess.Popen(['start', 'cmd', '/k', 'python NumberCalculator.py'], shell=True)