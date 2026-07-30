import logging
from pathlib import Path
import tempfile
from backend.services.image_upscaling_service import upscale_image

# Configure basic logging to check warning output
logging.basicConfig(level=logging.WARNING)

def test_upscale_fallback():
    print("Running test_upscale_fallback...")
    
    # 1. Create a dummy file in a temporary directory
    with tempfile.TemporaryDirectory() as tmpdir:
        dummy_file = Path(tmpdir) / "dummy.png"
        dummy_content = b"dummy image data"
        dummy_file.write_bytes(dummy_content)
        
        # 2. Call upscale_image
        try:
            result_path = upscale_image(dummy_file)
            
            # Assertions
            assert isinstance(result_path, Path), "Result should be a Path object"
            assert result_path == dummy_file, "Result path should be the same as input path"
            
            # Since the real upscaler URL is likely down or unreachable in test environment, 
            # the file content should remain unchanged
            content_after = result_path.read_bytes()
            assert content_after == dummy_content, "File content should be unchanged on fallback"
            
            print("SUCCESS: test_upscale_fallback passed successfully!")
        except Exception as e:
            print(f"FAILED: test_upscale_fallback failed with exception: {e}")
            raise e

if __name__ == "__main__":
    test_upscale_fallback()
