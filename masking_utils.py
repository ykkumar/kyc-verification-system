"""
Masking Utilities for KYC System
Provides functions to mask sensitive/confidential data
"""

import re
from typing import Dict, Any, Optional


def mask_phone_number(phone: str, show_last: int = 4) -> str:
    """
    Mask phone number showing only last N digits
    Example: +1234567890 -> +123***7890
    """
    if not phone or len(phone) < 4:
        return phone
    
    # Remove any non-digit characters for processing
    digits_only = re.sub(r'\D', '', phone)
    
    if len(digits_only) < show_last:
        return phone
    
    # Keep original format but mask digits
    masked = phone
    for i, char in enumerate(phone):
        if char.isdigit():
            # Find position from end of digits
            digit_pos_from_end = len(digits_only) - len(re.sub(r'\D', '', phone[i:]))
            if digit_pos_from_end > show_last:
                masked = masked[:i] + '*' + masked[i+1:]
    
    return masked


def mask_email(email: str, show_chars: int = 2) -> str:
    """
    Mask email address showing only first/last chars of username
    Example: john.doe@example.com -> jo*****e@example.com
    """
    if not email or '@' not in email:
        return email
    
    username, domain = email.split('@', 1)
    
    if len(username) <= show_chars * 2:
        return email  # Too short to mask meaningfully
    
    masked_username = (
        username[:show_chars] + 
        '*' * (len(username) - show_chars * 2) + 
        username[-show_chars:]
    )
    
    return f"{masked_username}@{domain}"


def mask_national_id(national_id: str, show_chars: int = 3) -> str:
    """
    Mask national ID showing only first and last chars
    Example: ABC123456789 -> ABC******789
    """
    if not national_id or len(national_id) <= show_chars * 2:
        return national_id
    
    return (
        national_id[:show_chars] + 
        '*' * (len(national_id) - show_chars * 2) + 
        national_id[-show_chars:]
    )


def mask_name(name: str, mask_middle: bool = True) -> str:
    """
    Mask name by hiding middle names or parts
    Example: John Michael Doe -> John M. Doe
    """
    if not name:
        return name
    
    parts = name.split()
    if len(parts) <= 2 or not mask_middle:
        return name
    
    # Keep first and last, mask middle
    masked_parts = [parts[0]]
    for middle in parts[1:-1]:
        masked_parts.append(middle[0] + '.')
    masked_parts.append(parts[-1])
    
    return ' '.join(masked_parts)


def mask_sensitive_data(data: Dict[str, Any], fields_to_mask: Dict[str, str] = None) -> Dict[str, Any]:
    """
    Mask sensitive data in a dictionary based on field configuration
    
    Args:
        data: Dictionary containing data to mask
        fields_to_mask: Dict mapping field names to masking types
                       {'phone': 'phone', 'email': 'email', 'national_id': 'id'}
    """
    if fields_to_mask is None:
        fields_to_mask = {
            'phone': 'phone',
            'email': 'email', 
            'national_id': 'id',
            'id_number': 'id',
            'ssn': 'id',
            'passport': 'id'
        }
    
    masked_data = data.copy()
    
    for field_name, mask_type in fields_to_mask.items():
        if field_name in masked_data and masked_data[field_name]:
            value = str(masked_data[field_name])
            
            if mask_type == 'phone':
                masked_data[field_name] = mask_phone_number(value)
            elif mask_type == 'email':
                masked_data[field_name] = mask_email(value)
            elif mask_type == 'id':
                masked_data[field_name] = mask_national_id(value)
            elif mask_type == 'name':
                masked_data[field_name] = mask_name(value)
    
    return masked_data


def apply_conditional_masking(data: Dict[str, Any], mask_enabled: bool = True, 
                             user_preferences: Dict[str, bool] = None) -> Dict[str, Any]:
    """
    Apply masking based on user preferences or system settings
    
    Args:
        data: Data to potentially mask
        mask_enabled: Global masking toggle
        user_preferences: Dict of field-specific masking preferences
    """
    if not mask_enabled:
        return data
    
    # Default masking preferences
    default_preferences = {
        'mask_phone': True,
        'mask_email': True,
        'mask_id': True,
        'mask_name': False
    }
    
    preferences = {**default_preferences, **(user_preferences or {})}
    
    masked_data = data.copy()
    
    # Apply masking based on preferences
    if preferences.get('mask_phone') and 'phone' in masked_data:
        masked_data['phone'] = mask_phone_number(masked_data['phone'])
    
    if preferences.get('mask_email') and 'email' in masked_data:
        masked_data['email'] = mask_email(masked_data['email'])
    
    if preferences.get('mask_id'):
        for field in ['national_id', 'id_number', 'ssn', 'passport']:
            if field in masked_data:
                masked_data[field] = mask_national_id(masked_data[field])
    
    if preferences.get('mask_name') and 'name' in masked_data:
        masked_data['name'] = mask_name(masked_data['name'])
    
    return masked_data


def get_masking_summary(original_data: Dict[str, Any], masked_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a summary of what fields were masked
    """
    summary = {
        'masked_fields': [],
        'total_fields': len(original_data),
        'masked_count': 0
    }
    
    for field, original_value in original_data.items():
        if field in masked_data:
            masked_value = masked_data[field]
            if str(original_value) != str(masked_value):
                summary['masked_fields'].append({
                    'field': field,
                    'original_length': len(str(original_value)),
                    'masked_length': len(str(masked_value)),
                    'mask_type': 'partial'
                })
                summary['masked_count'] += 1
    
    return summary


# Validation functions
def validate_masking_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate masking configuration
    """
    valid_config = {}
    valid_mask_types = ['phone', 'email', 'id', 'name', 'full']
    
    for field, mask_type in config.items():
        if mask_type in valid_mask_types:
            valid_config[field] = mask_type
        else:
            valid_config[field] = 'id'  # Default fallback
    
    return valid_config


# Example usage and testing
if __name__ == "__main__":
    # Test the masking functions
    test_data = {
        'name': 'John Michael Doe',
        'email': 'john.doe@example.com',
        'phone': '+1234567890',
        'national_id': 'ABC123456789',
        'ssn': '123-45-6789'
    }
    
    print("Original data:")
    for key, value in test_data.items():
        print(f"  {key}: {value}")
    
    print("\nMasked data:")
    masked = mask_sensitive_data(test_data)
    for key, value in masked.items():
        print(f"  {key}: {value}")
    
    print("\nMasking summary:")
    summary = get_masking_summary(test_data, masked)
    print(f"  Masked {summary['masked_count']} out of {summary['total_fields']} fields")
    for field_info in summary['masked_fields']:
        print(f"    {field_info['field']}: {field_info['original_length']} -> {field_info['masked_length']} chars") 