# Blog API - FastAPI REST Application

A modern REST API built with FastAPI for managing users and blog posts, featuring automatic data loading from Excel files, comprehensive validation, and cloud deployment.

## 🌐 Live Demo

- **API URL**: https://blog-api-456471719039.us-central1.run.app/
- **Interactive Documentation**: https://blog-api-456471719039.us-central1.run.app/docs


## 🛠️ Setup Instructions

### Prerequisites

- Python 3.11+
- Docker (optional for containerization)
- Google Cloud SDK (for deployment)
- Terraform (for infrastructure management)

### Local Development Setup

1. **download the project files**
   ```bash
   # Ensure you have all required files:
   # - main.py
   # - requirements.txt
   # - users.xlsx
   # - posts.xlsx
   # - Dockerfile
   # - test_main.py
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Access the API**
   - API endpoints: http://localhost:8080
   - Interactive documentation: http://localhost:8080/docs
   - Alternative documentation: http://localhost:8080/redoc

### Docker Setup

1. **Build Docker image**
   ```bash
   docker build -t blog-api .
   ```

2. **Run Docker container**
   ```bash
   docker run -p 8080:8080 blog-api
   ```

3. **Access the containerized API**
   - API endpoints: http://localhost:8080
   - Interactive documentation: http://localhost:8080/docs

## 🧪 Running Tests

```bash
# Install test dependencies
pip install pytest httpx

# Run all tests
pytest test_main.py


## 🚀 Deployment Instructions

### Google Cloud Run Deployment

#### Prerequisites
- Google Cloud account with billing enabled
- Google Cloud SDK installed and configured
- Docker installed

#### Step 1: Setup Google Cloud Project

```bash
# Login to Google Cloud
gcloud auth login

# Set your project ID
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

#### Step 2: Build and Push Docker Image

```bash
# Build and tag image for Google Container Registry
docker build -t gcr.io/YOUR_PROJECT_ID/blog-api .

# Push image to Google Container Registry
docker push gcr.io/YOUR_PROJECT_ID/blog-api
```

#### Step 3: Deploy to Cloud Run 

```bash
# Deploy to Cloud Run
gcloud run deploy blog-api \
  --image gcr.io/YOUR_PROJECT_ID/blog-api \
  --region us-central1 \
  --allow-unauthenticated \
  --platform managed \
  --port 8080
```


#### Step 4: Access Your Deployed API

After successful deployment, you'll receive a URL like:
```
https://blog-api-XXXXX-uc.a.run.app
```

### Terraform Infrastructure Deployment


#### Step 1: Configure Terraform Variables

```bash
cd terraform/
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values:
# project_id = "your-gcp-project-id"
# region = "us-central1"
```

#### Step 2: Deploy Infrastructure

```bash
# Initialize Terraform
terraform init

# Review planned changes
terraform plan

# Apply infrastructure changes
terraform apply
```

#### Step 3: Get Deployment URL

```bash
# Get the deployed service URL
terraform output cloud_run_url

```

### Manual Cloud Shell Deployment

1. **Open Google Cloud Console**
2. **Activate Cloud Shell**
3. **Upload project files** using Cloud Shell file upload
4. **Run deployment commands**:
   ```bash
   # Build and deploy in one command
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/blog-api
   
   # Deploy to Cloud Run
   gcloud run deploy blog-api \
     --image gcr.io/YOUR_PROJECT_ID/blog-api \
     --region us-central1 \
     --allow-unauthenticated
   ```

## 📊 API Usage Examples

### Users Endpoints

```bash
# List all users
curl "https://your-api-url.run.app/users"
https://blog-api-456471719039.us-central1.run.app/users

# Create a user
##  bash/linux version
curl -X POST "https://your-api-url.run.app/users" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "Lucas_Astrid@example.com",
    "username": "newuser",
    "first_name": "Lucas",
    "last_name": "Astrid",
    "is_active": false
  }'

##version powershell
Invoke-RestMethod -Uri "https://blog-api-456471719039.us-central1.run.app/users" `
  -Method POST `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{
    "email": "Lucas_Astrid@example.com",
    "username": "newuser",
    "first_name": "Lucas",
    "last_name": "Astrid",
    "is_active": false
  }'


# Get user with posts
curl "https://your-api-url.run.app/users/1"

# Update user
curl -X PUT "https://your-api-url.run.app/users/1" \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Updated Name"}'

# Delete user
curl -X DELETE "https://your-api-url.run.app/users/1"
```

### Posts Endpoints

```bash
# List posts with pagination
curl "https://your-api-url.run.app/posts?skip=0&limit=10"

# Filter posts by author
curl "https://your-api-url.run.app/posts?author_id=1"

# Create post for user
curl -X POST "https://your-api-url.run.app/users/1/posts" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My New Post",
    "content": "Post content here...",
    "is_published": true
  }'

# Get specific post
curl "https://your-api-url.run.app/posts/1"

# Update post
curl -X PUT "https://your-api-url.run.app/posts/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'

# Delete post
curl -X DELETE "https://your-api-url.run.app/posts/1"
```

## OR USE INTERACTIVE API DOCUMENTATION 
You can explore and test the API directly through the interactive Swagger UI:  
[https://blog-api-456471719039.us-central1.run.app/docs](https://blog-api-456471719039.us-central1.run.app/docs)

![Interactive API Documentation](images/create_users_1.png)
![Interactive API Documentation](images/create_users_2.png)
![Interactive API Documentation](images/create_users_3.png)
![Interactive API Documentation](images/create_post_1.png)
![Interactive API Documentation](images/create_post_2.png)
![Interactive API Documentation](images/create_post_3.png)



## 📁 Project Structure

```
blog-api/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker configuration
├── test_main.py           # Unit tests
├── users.xlsx             # Sample user data
├── posts.xlsx             # Sample post data
├── README.md              # This file
└── terraform/             # Infrastructure as Code
    ├── main.tf
    ├── variables.tf
    ├── outputs.tf
    └── terraform.tfvars.example
```

## 📋 Data Format

### users.csv Structure
- id, email, username, first_name, last_name, is_active, created_at

### posts.csv Structure  
- id, title, content, author_id, is_published, created_at

## 🔧 Configuration

### Environment Variables

- `ENVIRONMENT`: Application environment (development/production)
- `PORT`: Server port (default: 8080 for Cloud Run, 8080 for local)
- `DATABASE_URL`: Database connection string (default: SQLite)

### Database

The application uses SQLite by default and automatically loads data from Excel files on startup. Data is loaded only once to prevent duplicates.

## 🐛 Troubleshooting

### Common Issues

1. **Missing dependencies**: Run `pip install -r requirements.txt`
2. **Docker build fails**: Check Dockerfile syntax and dependencies
3. **Cloud Run deployment fails**: Verify billing is enabled and APIs are activated


## 🏗️ Technical Stack

- **Framework**: FastAPI
- **Database**: SQLite
- **ORM**: SQLAlchemy  
- **Validation**: Pydantic
- **Testing**: pytest
- **Containerization**: Docker
- **Cloud Platform**: Google Cloud Run
- **Infrastructure**: Terraform
- **Documentation**: OpenAPI/Swagger (automatic)