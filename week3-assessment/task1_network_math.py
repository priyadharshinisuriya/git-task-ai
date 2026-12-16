import numpy as np
import torch


x, y = np.array([1.0, 2.0]), 1.0
W1, b1 = np.array([[0.5, -0.2], [0.3, 0.4]]), np.array([0.1, 0.1])
W2, b2 = np.array([0.6, 0.5]), -0.2
lr = 0.1

def forward(W1, b1, W2, b2):
    z1 = W1 @ x + b1
    h = np.maximum(0, z1)                               
    p = 1 / (1 + np.exp(-(W2 @ h + b2)))                
    loss = -(y * np.log(p) + (1 - y) * np.log(1 - p))   
    return z1, h, p, loss

z1, h, p, loss = forward(W1, b1, W2, b2)
print(f"hidden={h}, prediction={p:.4f}, loss={loss:.4f}")


dz2 = p - y                      
dW2, db2 = dz2 * h, dz2
dz1 = dz2 * W2 * (z1 > 0)       
dW1, db1 = np.outer(dz1, x), dz1
print("dW1=\n", dW1, "\ndW2=", dW2)


tW1, tb1, tW2, tb2 = [torch.tensor(v, dtype=torch.float64, requires_grad=True)
                      for v in (W1, b1, W2, b2)]
out = tW2 @ torch.relu(tW1 @ torch.tensor(x) + tb1) + tb2
torch.nn.functional.binary_cross_entropy_with_logits(
    out, torch.tensor(y, dtype=torch.float64)).backward()
print("Matches autograd:", np.allclose(dW1, tW1.grad.numpy()) and np.allclose(dW2, tW2.grad.numpy()))


new_loss = forward(W1 - lr*dW1, b1 - lr*db1, W2 - lr*dW2, b2 - lr*db2)[3]
print(f"loss before={loss:.4f}, after={new_loss:.4f}")