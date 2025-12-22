import random
from typing import Tuple, Optional

def select_motion_preset(seed: int) -> dict:
    """
    Select a motion preset for the Ken Burns effect.
    
    Presets define the type of motion:
    - zoom_in: Dramatic zoom in (start wide, end tight)
    - zoom_out: Dramatic zoom out (start tight, end wide)
    - pan_left: Move from right to left
    - pan_right: Move from left to right
    - pan_up: Move from bottom to top
    - pan_down: Move from top to bottom
    - zoom_pan: Combine zoom with directional pan
    - random: Random start/end positions (default behavior)
    
    Returns:
        dict with keys: 'type', 'zoom_start', 'zoom_end', 'direction'
    """
    rnd = random.Random(seed)
    
    # Weight distribution: 60% random, 40% presets
    preset_roll = rnd.random()
    
    if preset_roll < 0.60:
        # Random motion (default behavior)
        return {
            'type': 'random',
            'zoom_start': None,  # Will be random
            'zoom_end': None,    # Will be random
            'direction': None,
            'rotation_start': rnd.uniform(-5, 5),
            'rotation_end': rnd.uniform(-5, 5)
        }
    
    # Select preset type
    presets = ['zoom_in', 'zoom_out', 'pan_left', 'pan_right', 'pan_up', 'pan_down', 'zoom_pan']
    preset_type = rnd.choice(presets)
    
    # Define preset parameters
    if preset_type == 'zoom_in':
        return {
            'type': 'zoom_in',
            'zoom_start': rnd.uniform(1.0, 1.3),
            'zoom_end': rnd.uniform(2.2, 2.8),
            'direction': 'center',
            'rotation_start': rnd.uniform(-3, 3),
            'rotation_end': rnd.uniform(-3, 3)
        }
    
    elif preset_type == 'zoom_out':
        return {
            'type': 'zoom_out',
            'zoom_start': rnd.uniform(2.2, 2.8),
            'zoom_end': rnd.uniform(1.0, 1.3),
            'direction': 'center',
            'rotation_start': rnd.uniform(-3, 3),
            'rotation_end': rnd.uniform(-3, 3)
        }
    
    elif preset_type == 'pan_left':
        return {
            'type': 'pan_left',
            'zoom_start': rnd.uniform(1.2, 1.8),
            'zoom_end': rnd.uniform(1.2, 1.8),
            'direction': 'left',
            'rotation_start': rnd.uniform(-2, 2),
            'rotation_end': rnd.uniform(-2, 2)
        }
    
    elif preset_type == 'pan_right':
        return {
            'type': 'pan_right',
            'zoom_start': rnd.uniform(1.2, 1.8),
            'zoom_end': rnd.uniform(1.2, 1.8),
            'direction': 'right',
            'rotation_start': rnd.uniform(-2, 2),
            'rotation_end': rnd.uniform(-2, 2)
        }
    
    elif preset_type == 'pan_up':
        return {
            'type': 'pan_up',
            'zoom_start': rnd.uniform(1.2, 1.8),
            'zoom_end': rnd.uniform(1.2, 1.8),
            'direction': 'up',
            'rotation_start': rnd.uniform(-2, 2),
            'rotation_end': rnd.uniform(-2, 2)
        }
    
    elif preset_type == 'pan_down':
        return {
            'type': 'pan_down',
            'zoom_start': rnd.uniform(1.2, 1.8),
            'zoom_end': rnd.uniform(1.2, 1.8),
            'direction': 'down',
            'rotation_start': rnd.uniform(-2, 2),
            'rotation_end': rnd.uniform(-2, 2)
        }
    
    elif preset_type == 'zoom_pan':
        # Combine zoom with random direction
        directions = ['left', 'right', 'up', 'down']
        return {
            'type': 'zoom_pan',
            'zoom_start': rnd.uniform(1.0, 1.5),
            'zoom_end': rnd.uniform(2.0, 2.8),
            'direction': rnd.choice(directions),
            'rotation_start': rnd.uniform(-4, 4),
            'rotation_end': rnd.uniform(-4, 4)
        }
    
    # Fallback to random
    return {
        'type': 'random',
        'zoom_start': None,
        'zoom_end': None,
        'direction': None,
        'rotation_start': rnd.uniform(-5, 5),
        'rotation_end': rnd.uniform(-5, 5)
    }


def calculate_preset_position(
    preset: dict,
    img_w: int,
    img_h: int,
    w_crop: float,
    h_crop: float,
    is_start: bool,
    rnd: random.Random
) -> Tuple[float, float]:
    """
    Calculate position based on motion preset.
    
    Args:
        preset: Motion preset dict
        img_w, img_h: Image dimensions
        w_crop, h_crop: Crop dimensions
        is_start: True for start position, False for end position
        rnd: Random generator
    
    Returns:
        (x, y) center position
    """
    direction = preset.get('direction')
    preset_type = preset.get('type')
    
    # Safe boundaries
    min_x = w_crop / 2
    max_x = img_w - w_crop / 2
    min_y = h_crop / 2
    max_y = img_h - h_crop / 2
    
    # Center position
    center_x = img_w / 2
    center_y = img_h / 2
    
    if direction == 'left':
        # Pan from right to left
        if is_start:
            x = max_x - rnd.uniform(0, (max_x - min_x) * 0.1)  # Start right
        else:
            x = min_x + rnd.uniform(0, (max_x - min_x) * 0.1)  # End left
        y = rnd.uniform(min_y, max_y)
        
    elif direction == 'right':
        # Pan from left to right
        if is_start:
            x = min_x + rnd.uniform(0, (max_x - min_x) * 0.1)  # Start left
        else:
            x = max_x - rnd.uniform(0, (max_x - min_x) * 0.1)  # End right
        y = rnd.uniform(min_y, max_y)
        
    elif direction == 'up':
        # Pan from bottom to top
        x = rnd.uniform(min_x, max_x)
        if is_start:
            y = max_y - rnd.uniform(0, (max_y - min_y) * 0.1)  # Start bottom
        else:
            y = min_y + rnd.uniform(0, (max_y - min_y) * 0.1)  # End top
            
    elif direction == 'down':
        # Pan from top to bottom
        x = rnd.uniform(min_x, max_x)
        if is_start:
            y = min_y + rnd.uniform(0, (max_y - min_y) * 0.1)  # Start top
        else:
            y = max_y - rnd.uniform(0, (max_y - min_y) * 0.1)  # End bottom
            
    elif direction == 'center':
        # Zoom in/out from center with slight variation
        x = center_x + rnd.uniform(-w_crop * 0.1, w_crop * 0.1)
        y = center_y + rnd.uniform(-h_crop * 0.1, h_crop * 0.1)
        x = max(min_x, min(max_x, x))
        y = max(min_y, min(max_y, y))
        
    else:
        # Random position (default)
        x = rnd.uniform(min_x, max_x)
        y = rnd.uniform(min_y, max_y)
    
    return x, y
