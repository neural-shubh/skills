import string

import nltk
import pandas as pd
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

paragraph = """Wow!!! The movie was absolutely amazing, thrilling, and unforgettable!!! The hero rushed into the dark forest, fought the villain, saved the city, and escaped just in time—what a dramatic ending!!! 
The soundtrack was powerful, the scenes were intense, and the dialogue was emotional, mysterious, and full of suspense... 
'Run!!!', he shouted, 'Don't look back!!!' But then, suddenly, the lights went out, the rain started pouring, and everyone screamed!!! 
It was chaos, excitement, fear, and joy all at once!!!"""

               
sentences = nltk.sent_tokenize(paragraph)
stemmer = PorterStemmer()

# Stemming
for i in range(len(sentences)):
    words = nltk.word_tokenize(sentences[i])
    words = [stemmer.stem(word) for word in words if word not in set(stopwords.words('english'))]
    sentences[i] = ' '.join(words)   
    