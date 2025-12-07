# QUICK START GUIDE - TWO OPTIONS

## ✅ OPTION 1: Full MPI Version (Recommended - with parallel processing)

### Terminal 1 - Start MPI Server:
```powershell
python src\server\server.py
```

### Terminal 2 - Start Client:
```powershell
python src\client\client.py
```

---

## ✅ OPTION 2: Simple Version (If MPI has issues - easier testing)

### Terminal 1 - Start Simple Server:
```powershell
python src\server\simple_server.py
```

### Terminal 2 - Start Client:
```powershell
python src\client\client.py
```

**Note**: Simple server works exactly the same from client perspective, but doesn't use MPI parallelization.

---

## 🧪 Testing

Once server and client are running:

```
Select filter (1-4): 1
Enter image path: tests/test_images/sample_1_frog.jpg
```

Results will be saved to: `results/output_images/`

---

## 🔧 If You Get Errors

### Error: "Connection refused"
- Make sure server is running FIRST
- Check if port 5555 is available

### Error: "Image file not found"
- Use full path: `C:\path\to\image.jpg`
- Or use relative path: `tests\test_images\sample_1_frog.jpg`
- Make sure test images are extracted: `python extract_cifar_images.py`

### Error: "MPI not found" or MPI errors
- Use Simple Server instead: `python src\server\simple_server.py`
- Works the same, just without parallel processing

---

## ✨ Test Each Filter

```
Filter 1 (Grayscale):  tests/test_images/sample_1_frog.jpg
Filter 2 (Blur):       tests/test_images/sample_10_cat.jpg  
Filter 3 (Edge):       tests/test_images/sample_8_horse.jpg
```

---

## 📝 Summary

**For full parallel processing:**
- Terminal 1: `python src\server\server.py`  
- Terminal 2: `python src\client\client.py`

**For simple testing (no MPI):**
- Terminal 1: `python src\server\simple_server.py`  
- Terminal 2: `python src\client\client.py`

**Both work with the same client!** 🎉
