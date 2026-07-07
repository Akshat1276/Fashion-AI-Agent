from backend.services.instagram_service import InstagramService

instagram = InstagramService()

result = instagram.post_image(
    "https://res.cloudinary.com/s4zckgii/image/upload/v1783380060/y2g9oycwtlgfisaorzpr.jpg"
)

print(result)