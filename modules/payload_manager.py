"""
Payload Manager - Handle custom payloads dan template management
"""

import os
import json

class PayloadManager:
    def __init__(self, templates_file="templates.json", payloads_folder="payloads"):
        self.templates_file = templates_file
        self.payloads_folder = payloads_folder
        self.templates = self._load_templates()
    
    def _load_templates(self):
        """Load templates dari JSON file."""
        try:
            with open(self.templates_file, 'r', encoding='utf-8') as f:
                return json.loads(f.read())
        except FileNotFoundError:
            print(f"[!] File {self.templates_file} tidak ditemukan!")
            return []
    
    def get_template_payload(self, template_name):
        """Get payload content dari template."""
        template = next((t for t in self.templates if t['templateName'] == template_name), None)
        if not template:
            return None
        
        filename = template['filename']
        filepath = os.path.join(self.payloads_folder, filename)
        
        try:
            with open(filepath, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            print(f"[!] Payload file tidak ditemukan: {filepath}")
            return None
    
    def get_all_templates(self):
        """Get list semua templates."""
        return self.templates
    
    def get_template_by_name(self, name):
        """Get template by name."""
        return next((t for t in self.templates if t['templateName'] == name), None)
    
    def load_custom_payload(self, filepath):
        """Load custom payload dari file."""
        try:
            with open(filepath, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            print(f"[!] Custom payload tidak ditemukan: {filepath}")
            return None
        except Exception as e:
            print(f"[!] Error loading custom payload: {str(e)}")
            return None
    
    def create_inline_payload(self, code):
        """Create payload dari inline PHP code."""
        # Ensure PHP tags
        code = code.strip()
        if not code.startswith('<?'):
            code = f"<?php\n{code}\n?>"
        
        return code.encode('utf-8')
    
    def inject_variables(self, payload, variables):
        """Inject dynamic variables ke payload."""
        if isinstance(payload, bytes):
            payload_str = payload.decode('utf-8', errors='ignore')
        else:
            payload_str = payload
        
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            payload_str = payload_str.replace(placeholder, str(value))
        
        return payload_str.encode('utf-8')
    
    def get_payload_info(self, payload_type, payload_source):
        """
        Get payload content based on type.
        
        payload_type: 'template', 'custom', 'inline'
        payload_source: template name, file path, or code string
        """
        if payload_type == 'template':
            return self.get_template_payload(payload_source)
        elif payload_type == 'custom':
            return self.load_custom_payload(payload_source)
        elif payload_type == 'inline':
            return self.create_inline_payload(payload_source)
        else:
            return None

if __name__ == "__main__":
    # Test
    pm = PayloadManager()
    print("Templates available:", [t['templateName'] for t in pm.get_all_templates()])
    
    # Test inline payload
    inline = pm.create_inline_payload("system('id');")
    print("\nInline payload:", inline)
