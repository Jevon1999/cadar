"""
Filename Obfuscator - Generate berbagai variasi nama file untuk bypass
"""

import random
import string
import datetime

class FilenameObfuscator:
    def __init__(self, level=2):
        """
        Level 0: Random (abc12345)
        Level 1: Legit names (profile_photo, user_avatar)
        Level 2: Datetime based (IMG_20241214_123456)
        Level 3: Unicode tricks (shell\x00, file%00)
        Level 4: All combined
        """
        self.level = level
        
        self.legit_prefixes = [
            'profile', 'avatar', 'photo', 'image', 'picture', 'user', 'document',
            'file', 'data', 'report', 'backup', 'temp', 'test', 'upload',
            'IMG', 'DSC', 'screenshot', 'scan', 'invoice', 'receipt'
        ]
        
        self.legit_suffixes = [
            'photo', 'pic', 'img', 'avatar', 'profile', 'user', 'doc',
            'file', 'data', 'final', 'new', 'old', 'backup', 'copy'
        ]
    
    def generate(self, extension='php'):
        """Generate filename based on obfuscation level."""
        if self.level == 0:
            return self._random()
        elif self.level == 1:
            return self._legit()
        elif self.level == 2:
            return self._datetime()
        elif self.level == 3:
            return self._unicode()
        elif self.level == 4:
            # Mix all techniques
            techniques = [self._random, self._legit, self._datetime, self._unicode]
            return random.choice(techniques)()
        else:
            return self._random()
    
    def _random(self):
        """Generate random alphanumeric string."""
        length = random.randint(6, 12)
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
    
    def _legit(self):
        """Generate legit-looking filename."""
        patterns = [
            f"{random.choice(self.legit_prefixes)}_{random.choice(self.legit_suffixes)}",
            f"{random.choice(self.legit_prefixes)}_{random.randint(1, 999)}",
            f"{random.choice(self.legit_prefixes)}{random.randint(10, 99)}",
            f"{random.choice(self.legit_suffixes)}_{random.choice(string.ascii_lowercase)}{random.randint(1, 99)}"
        ]
        return random.choice(patterns)
    
    def _datetime(self):
        """Generate datetime-based filename."""
        now = datetime.datetime.now()
        patterns = [
            f"IMG_{now.strftime('%Y%m%d_%H%M%S')}",
            f"DSC_{now.strftime('%Y%m%d_%H%M%S')}",
            f"screenshot_{now.strftime('%Y-%m-%d')}",
            f"photo_{now.strftime('%d%m%Y')}_{random.randint(1, 999)}",
            f"file_{now.strftime('%Y%m%d')}",
            f"backup_{now.strftime('%d%m%y')}"
        ]
        return random.choice(patterns)
    
    def _unicode(self):
        """Generate filename with unicode/null byte tricks."""
        base = self._random()
        tricks = [
            base,  # Normal
            f"{base}\\x00",  # Null byte
            f"{base}%00",  # URL encoded null
            f"{base}\u0000",  # Unicode null
        ]
        return random.choice(tricks)
    
    def generate_with_case_variation(self, filename):
        """Generate case variations (ShElL.PhP)."""
        variations = [filename]
        
        # Random case mixing
        mixed = ''.join(random.choice([c.upper(), c.lower()]) if c.isalpha() else c for c in filename)
        variations.append(mixed)
        
        # First letter uppercase
        variations.append(filename.capitalize())
        
        # All uppercase
        variations.append(filename.upper())
        
        return variations

if __name__ == "__main__":
    # Test
    for level in range(5):
        print(f"\n=== Level {level} ===")
        obf = FilenameObfuscator(level)
        for i in range(5):
            print(obf.generate())
