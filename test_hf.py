from transformers import pipeline

generator = pipeline("text-generation", model="distilgpt2")
result = generator("Say hello!", max_length=20)
print(result)

"""
This script uses the Hugging Face Transformers library to generate text. 
- It loads a pre-trained model called 'distilgpt2' (a smaller version of GPT-2). 
- The pipeline "text-generation" is used for completing or continuing text prompts. 
- The generator is given the prompt "Say hello!" and asked to create up to 20 tokens of output. 
- Finally, it prints the generated result. 
This is a simple demo of how AI language models can be used for text generation.
"""
