from nist_qa.benchmark.validation import validate
from nist_qa.config import guard

guard()
print(len(validate()))
