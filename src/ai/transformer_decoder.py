"""
Decoder-Only Transformer for Secure Chat Tool
Implements attention mechanisms for understanding relationships in text
and outputs tokens step by step to generate text.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import logging
from typing import List, Dict, Optional, Tuple
import json
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MultiHeadAttention(nn.Module):
    """Multi-head attention mechanism for transformer decoder"""
    
    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0
        
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_k = d_model // n_heads
        
        self.w_q = nn.Linear(d_model, d_model)
        self.w_k = nn.Linear(d_model, d_model)
        self.w_v = nn.Linear(d_model, d_model)
        self.w_o = nn.Linear(d_model, d_model)
        
        self.dropout = nn.Dropout(dropout)
        self.scale = torch.sqrt(torch.FloatTensor([self.d_k]))
        
    def forward(self, query, key, value, mask=None):
        batch_size = query.shape[0]
        
        # Linear transformations and reshape
        Q = self.w_q(query).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        K = self.w_k(key).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        V = self.w_v(value).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        
        # Scaled dot-product attention
        attention = torch.matmul(Q, K.transpose(-2, -1)) / self.scale.to(Q.device)
        
        if mask is not None:
            attention = attention.masked_fill(mask == 0, -1e9)
        
        attention = F.softmax(attention, dim=-1)
        attention = self.dropout(attention)
        
        # Apply attention to values
        out = torch.matmul(attention, V)
        
        # Concatenate heads and put through final linear layer
        out = out.transpose(1, 2).contiguous().view(batch_size, -1, self.d_model)
        out = self.w_o(out)
        
        return out, attention

class FeedForward(nn.Module):
    """Position-wise feed forward network"""
    
    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x):
        return self.linear2(self.dropout(F.gelu(self.linear1(x))))

class DecoderLayer(nn.Module):
    """Single transformer decoder layer"""
    
    def __init__(self, d_model: int, n_heads: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.self_attention = MultiHeadAttention(d_model, n_heads, dropout)
        self.feed_forward = FeedForward(d_model, d_ff, dropout)
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)
        
    def forward(self, x, mask=None):
        # Self-attention with residual connection and layer norm
        attn_out, attention_weights = self.self_attention(x, x, x, mask)
        x = self.norm1(x + self.dropout(attn_out))
        
        # Feed forward with residual connection and layer norm
        ff_out = self.feed_forward(x)
        x = self.norm2(x + self.dropout(ff_out))
        
        return x, attention_weights

class PositionalEncoding(nn.Module):
    """Positional encoding for transformer"""
    
    def __init__(self, d_model: int, max_len: int = 5000):
        super().__init__()
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len).unsqueeze(1).float()
        
        div_term = torch.exp(torch.arange(0, d_model, 2).float() *
                           -(np.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        
        self.register_buffer('pe', pe.unsqueeze(0))
        
    def forward(self, x):
        return x + self.pe[:, :x.size(1)]

class SecureDecoderTransformer(nn.Module):
    """
    Decoder-Only Transformer for secure chat applications
    Features:
    - Causal attention masking for autoregressive generation
    - Security-aware text processing
    - Step-by-step token generation
    - Context understanding through attention mechanisms
    """
    
    def __init__(self, vocab_size: int, d_model: int = 512, n_heads: int = 8, 
                 n_layers: int = 6, d_ff: int = 2048, max_len: int = 1024,
                 dropout: float = 0.1):
        super().__init__()
        
        self.d_model = d_model
        self.vocab_size = vocab_size
        self.max_len = max_len
        
        # Embedding layers
        self.token_embedding = nn.Embedding(vocab_size, d_model)
        self.positional_encoding = PositionalEncoding(d_model, max_len)
        
        # Transformer decoder layers
        self.layers = nn.ModuleList([
            DecoderLayer(d_model, n_heads, d_ff, dropout)
            for _ in range(n_layers)
        ])
        
        # Output projection
        self.ln_f = nn.LayerNorm(d_model)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)
        
        # Security features
        self.security_filter = SecurityFilter()
        
        # Initialize weights
        self.apply(self._init_weights)
        
        logger.info(f"Initialized SecureDecoderTransformer with {sum(p.numel() for p in self.parameters())} parameters")
    
    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
    
    def create_causal_mask(self, seq_len: int):
        """Create causal mask for autoregressive generation"""
        mask = torch.tril(torch.ones(seq_len, seq_len))
        return mask.unsqueeze(0).unsqueeze(0)
    
    def forward(self, input_ids: torch.Tensor, attention_mask: Optional[torch.Tensor] = None):
        batch_size, seq_len = input_ids.shape
        
        # Token embeddings with scaling
        x = self.token_embedding(input_ids) * np.sqrt(self.d_model)
        
        # Add positional encoding
        x = self.positional_encoding(x)
        
        # Create causal mask
        causal_mask = self.create_causal_mask(seq_len).to(input_ids.device)
        
        # Apply attention mask if provided
        if attention_mask is not None:
            attention_mask = attention_mask.unsqueeze(1).unsqueeze(2)
            causal_mask = causal_mask * attention_mask
        
        # Pass through decoder layers
        attention_weights = []
        for layer in self.layers:
            x, attn_weights = layer(x, causal_mask)
            attention_weights.append(attn_weights)
        
        # Final layer norm and projection
        x = self.ln_f(x)
        logits = self.lm_head(x)
        
        return {
            'logits': logits,
            'attention_weights': attention_weights,
            'last_hidden_state': x
        }
    
    def generate_step_by_step(self, input_ids: torch.Tensor, max_new_tokens: int = 50,
                             temperature: float = 1.0, top_k: int = 50, top_p: float = 0.95):
        """Generate text step by step using autoregressive decoding"""
        self.eval()
        
        with torch.no_grad():
            generated_tokens = []
            current_input = input_ids.clone()
            
            for step in range(max_new_tokens):
                # Security check on current input
                if not self.security_filter.is_safe_input(current_input):
                    logger.warning("Security filter triggered during generation")
                    break
                
                # Forward pass
                outputs = self.forward(current_input)
                logits = outputs['logits']
                
                # Get logits for the last token
                next_token_logits = logits[0, -1, :] / temperature
                
                # Apply top-k and top-p filtering
                if top_k > 0:
                    top_k_logits, top_k_indices = torch.topk(next_token_logits, top_k)
                    next_token_logits = torch.full_like(next_token_logits, float('-inf'))
                    next_token_logits[top_k_indices] = top_k_logits
                
                if top_p < 1.0:
                    sorted_logits, sorted_indices = torch.sort(next_token_logits, descending=True)
                    cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                    sorted_indices_to_remove = cumulative_probs > top_p
                    sorted_indices_to_remove[1:] = sorted_indices_to_remove[:-1].clone()
                    sorted_indices_to_remove[0] = 0
                    indices_to_remove = sorted_indices[sorted_indices_to_remove]
                    next_token_logits[indices_to_remove] = float('-inf')
                
                # Sample next token
                probs = F.softmax(next_token_logits, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)
                
                # Add to generated tokens and update input
                generated_tokens.append(next_token.item())
                current_input = torch.cat([current_input, next_token.unsqueeze(0)], dim=-1)
                
                # Check for stop conditions
                if next_token.item() == 0:  # EOS token
                    break
                
                # Limit context window
                if current_input.size(1) > self.max_len:
                    current_input = current_input[:, -self.max_len:]
            
            return generated_tokens

class SecurityFilter:
    """Security filter for chat content"""
    
    def __init__(self):
        self.blocked_patterns = [
            r'(?i)password\s*[:=]\s*\w+',
            r'(?i)api[_\s]*key\s*[:=]\s*\w+',
            r'(?i)token\s*[:=]\s*\w+',
            r'(?i)secret\s*[:=]\s*\w+',
        ]
        self.max_token_length = 1000
        
    def is_safe_input(self, input_ids: torch.Tensor) -> bool:
        """Check if input is safe for processing"""
        # Check sequence length
        if input_ids.size(1) > self.max_token_length:
            return False
        
        # Additional security checks can be added here
        return True
    
    def filter_text(self, text: str) -> str:
        """Filter potentially sensitive content from text"""
        import re
        
        filtered_text = text
        for pattern in self.blocked_patterns:
            filtered_text = re.sub(pattern, '[FILTERED]', filtered_text)
        
        return filtered_text

class TransformerTokenizer:
    """Simple tokenizer for the transformer"""
    
    def __init__(self, vocab_size: int = 10000):
        self.vocab_size = vocab_size
        self.token_to_id = {}
        self.id_to_token = {}
        self.special_tokens = {
            '<PAD>': 0,
            '<UNK>': 1,
            '<BOS>': 2,
            '<EOS>': 3
        }
        
        # Initialize with special tokens
        for token, id in self.special_tokens.items():
            self.token_to_id[token] = id
            self.id_to_token[id] = token
        
        self.next_id = len(self.special_tokens)
    
    def encode(self, text: str) -> List[int]:
        """Encode text to token ids"""
        # Simple word-based tokenization (can be replaced with more sophisticated methods)
        tokens = text.lower().split()
        token_ids = [self.special_tokens['<BOS>']]
        
        for token in tokens:
            if token in self.token_to_id:
                token_ids.append(self.token_to_id[token])
            else:
                if self.next_id < self.vocab_size:
                    self.token_to_id[token] = self.next_id
                    self.id_to_token[self.next_id] = token
                    token_ids.append(self.next_id)
                    self.next_id += 1
                else:
                    token_ids.append(self.special_tokens['<UNK>'])
        
        token_ids.append(self.special_tokens['<EOS>'])
        return token_ids
    
    def decode(self, token_ids: List[int]) -> str:
        """Decode token ids to text"""
        tokens = []
        for id in token_ids:
            if id in self.id_to_token:
                token = self.id_to_token[id]
                if token not in ['<PAD>', '<BOS>', '<EOS>']:
                    tokens.append(token)
        
        return ' '.join(tokens)

# Example usage and testing
if __name__ == "__main__":
    # Initialize components
    vocab_size = 10000
    tokenizer = TransformerTokenizer(vocab_size)
    model = SecureDecoderTransformer(vocab_size)
    
    # Test the model
    test_text = "Hello, this is a secure chat message."
    token_ids = tokenizer.encode(test_text)
    input_tensor = torch.tensor([token_ids])
    
    print(f"Input text: {test_text}")
    print(f"Token IDs: {token_ids}")
    
    # Forward pass
    with torch.no_grad():
        outputs = model(input_tensor)
        print(f"Output shape: {outputs['logits'].shape}")
        print(f"Number of attention layers: {len(outputs['attention_weights'])}")
    
    # Test generation
    generated_tokens = model.generate_step_by_step(input_tensor[:, :-1], max_new_tokens=10)
    generated_text = tokenizer.decode(generated_tokens)
    print(f"Generated text: {generated_text}") 