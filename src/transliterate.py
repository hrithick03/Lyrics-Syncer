import requests
import json

def transliterate_tanglish_to_tamil(tanglish_text):
    """
    Uses the Google Input Tools API to seamlessly convert 
    informal Tanglish text into Tamil Unicode script.
    """
    lines = tanglish_text.split('\n')
    tamil_lines = []
    
    url = "https://inputtools.google.com/request?text={}&itc=ta-t-i0-und&num=1&cp=0&cs=1&ie=utf-8&oe=utf-8&app=demopage"
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            tamil_lines.append("")
            continue
            
        try:
            # Process word by word for the API
            words = line_clean.split()
            transliterated_words = []
            
            for word in words:
                response = requests.get(url.format(word))
                data = response.json()
                
                if data[0] == 'SUCCESS':
                    # Extract the top transliteration result
                    transliterated_words.append(data[1][0][1][0])
                else:
                    transliterated_words.append(word)
                    
            tamil_lines.append(" ".join(transliterated_words))
        except Exception as e:
            print(f"Transliteration failed for line: {line_clean}. Error: {e}")
            tamil_lines.append(line_clean)
            
    return "\n".join(tamil_lines)

if __name__ == "__main__":
    # Test
    sample = "Pani saaral pola vandha pen nee dhaane"
    print(f"Tanglish: {sample}")
    print(f"Tamil: {transliterate_tanglish_to_tamil(sample)}")

