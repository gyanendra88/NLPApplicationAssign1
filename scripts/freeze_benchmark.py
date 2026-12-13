from nist_qa.benchmark.freeze import frozen
from nist_qa.config import guard

guard()
print(frozen(True)[1])
