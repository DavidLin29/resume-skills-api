from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel
import re
app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://resume-website-front-end.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



skills_list = [
    # Programming Languages
    "python","java","javascript","typescript","c","c++","c#","go","rust","ruby","php","swift","kotlin",
    "r","matlab","scala","dart","bash","powershell","groovy","objective-c","solidity","haskell",
    "lua","elixir","perl","julia","fortran","cobol","assembly","zig","nim","crystal","f#","apex",

    # Backend & Systems
    "rest","rest api","graphql","grpc","websockets","microservices","monolith","event driven architecture",
    "distributed systems","api design","api versioning","authentication","authorization","oauth","jwt",
    "rate limiting","load balancing","caching","message queues","pub sub","background jobs","cron jobs",
    "webhooks","high availability","fault tolerance","horizontal scaling","vertical scaling",
    "reverse proxy","nginx","apache","iis","service discovery","circuit breaker",

    # Frontend & Web
    "html","css","dom","responsive design","accessibility","react","next.js","vue","angular","svelte",
    "tailwind","bootstrap","material ui","redux","zustand","webpack","vite","babel","seo","pwa",
    "css grid","flexbox","web performance","lighthouse",

    # Databases & Storage
    "sql","nosql","postgresql","mysql","mariadb","sqlite","sql server","oracle","mongodb","dynamodb",
    "cassandra","redis","memcached","elasticsearch","opensearch","neo4j","influxdb","snowflake",
    "redshift","bigquery","data modeling","schema design","indexing","query optimization",
    "transactions","acid","normalization","denormalization",

    # Data Engineering
    "etl","elt","data pipelines","data ingestion","data cleaning","data validation","data normalization",
    "data enrichment","data deduplication","batch processing","stream processing","apache spark",
    "pyspark","apache kafka","apache flink","airflow","dagster","prefect","dbt","data warehouse",
    "data lake","delta lake","parquet","avro","orc","schema evolution","data lineage",
    "data governance","data quality",

    # Data Analysis
    "data analysis","exploratory data analysis","eda","descriptive statistics","inferential statistics",
    "hypothesis testing","a/b testing","regression","correlation","time series analysis",
    "cohort analysis","funnel analysis","churn analysis","forecasting","feature engineering",
    "data visualization","tableau","power bi","looker","matplotlib","seaborn","plotly","ggplot",
    "excel","google sheets","pivot tables","dashboards","kpis","sql analytics","window functions","ctes",

    # Machine Learning & Data Science
    "machine learning","supervised learning","unsupervised learning","reinforcement learning",
    "linear regression","logistic regression","decision trees","random forest","gradient boosting",
    "xgboost","lightgbm","catboost","k means","pca","svm","naive bayes","neural networks",
    "deep learning","cnn","rnn","lstm","transformers","nlp","tokenization","text preprocessing",
    "named entity recognition","topic modeling","sentiment analysis","recommendation systems",
    "model evaluation","cross validation","hyperparameter tuning","model interpretability",
    "bias detection","fairness",

    # AI / ML Tools
    "scikit learn","tensorflow","keras","pytorch","hugging face","spacy","nltk","opencv",
    "mlflow","weights and biases","kubeflow","onnx","model deployment","model monitoring",
    "data drift","feature store","prompt engineering","llm fine tuning",
    "retrieval augmented generation","vector database","faiss","pinecone","chromadb",

    # Cloud & DevOps
    "aws","azure","gcp","ec2","s3","rds","lambda","ecs","eks","iam","vpc","cloudformation","terraform",
    "docker","docker compose","kubernetes","helm","ci cd","github actions","gitlab ci","jenkins",
    "monitoring","logging","prometheus","grafana","datadog","cloudwatch",
    "blue green deployment","canary deployment",

    # Security
    "secure coding","owasp","authentication systems","authorization models","rbac","abac",
    "encryption","hashing","tls","https","secrets management","key rotation",
    "penetration testing","vulnerability scanning","threat modeling","incident response",
    "gdpr","hipaa","soc2","iso 27001",

    # Software Engineering Practices
    "object oriented programming","functional programming","design patterns","solid principles",
    "clean architecture","domain driven design","tdd","unit testing","integration testing",
    "end to end testing","mocking","code reviews","refactoring","technical debt",
    "documentation","api documentation","version control","git","github","gitlab",
    "branching strategies","agile","scrum","kanban",

    # Product & Business
    "product strategy","roadmapping","requirements gathering","stakeholder management",
    "user stories","acceptance criteria","market research","competitive analysis",
    "metrics definition","okrs","cost benefit analysis","roi analysis",
    "pricing models","experiment design","user feedback","customer segmentation",

    # Leadership & Soft Skills
    "communication","technical writing","public speaking","collaboration","team leadership",
    "mentorship","coaching","conflict resolution","decision making","strategic thinking",
    "problem solving","critical thinking","time management","prioritization","delegation",
    "accountability","ownership","adaptability","emotional intelligence","negotiation",
    "influence","project management","risk management","change management"
]


class ExtractRequest(BaseModel):
    text:str

class SkillMatch(BaseModel):
    job_text: str
    resume_text: str
    
    
def extract_skills(text):
    text_lower = text.lower()
    clean_lower_text = re.sub(r'[^a-z0-9\s\+#]', ' ', text_lower)
    result = []
    
    for skill in skills_list:
        count = clean_lower_text.count(skill.lower())
        if count > 0:
            result.append({"skill": skill, "count": count})
            
    result.sort(key=lambda x: x["count"], reverse=True)
    return result
    
@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract")
def extraction(request: ExtractRequest):
    text = request.text 
    return {"skills": extract_skills(text)}

@app.post("/match")
def match(request: SkillMatch):
    job_text_result = extract_skills(request.job_text)
    resume_text_result = extract_skills(request.resume_text)
    
    job_set = {item["skill"] for item in job_text_result}
    resume_set = {item["skill"] for item in resume_text_result}
    
    matched = sorted(list(job_set & resume_set))
    missing = sorted(list(job_set - resume_set))
    
    if len(job_set) == 0:
        match_score = 0
    else:
        match_score = round((len(matched) / len(job_set)) * 100, 2)
    
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_score": match_score
    }