import sys
import os

# ✅ Step 1: Add your project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# ✅ Step 2: Import the generate_text function
from External_APIs.gemini import generate_text

# ✅ Step 3: Use the function
response = generate_text("who is salman khan")
print(response)
