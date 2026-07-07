from backend.services.cloudinary_service import upload_image

url = upload_image(
    "backend/output/generated/ded9ff58-3ee0-46c2-b771-527d3b7703ca.jpg"
)

print(url)