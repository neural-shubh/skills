import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from ntlk.stem import WordNetLemmatizer

para = """Wow!!! The movie was absolutely amazing, thrilling, and unforgettable!!! The hero rushed into the dark forest, fought the villain, saved the city, and escaped just in time—what a dramatic ending!!! 
The soundtrack was powerful, the scenes were intense, and the dialogue was emotional, mysterious, and full of suspense... 
'Run!!!', he shouted, 'Don't look back!!!' But then, suddenly, the lights went out, the rain started pouring, and everyone screamed!!! 
It was chaos, excitement, fear, and joy all at once!!!"""

ps = PorterStemmer()
wordnet = WordNetLemmatizer()
sentencs = nltk.tokenize(para)
corpus = []

for i in range(len(sentence)):
    review = re.sub('[^a-zA-Z]', ' ', sentence[i])
    review = review.lower()
    review = review.split()
    review = [wordnet.lemmatize(word) for word in review if not word in set(stopwords.words('english'))]
    review = ' '.join(review)
    corpus.append(review)

    from sklearn.feature_extraction.text import TfidfVectorizer
    cv = TfidfVectorizer()

    a = cv.fit_transform(corpus).toarray()
