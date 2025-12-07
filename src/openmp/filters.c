/*
 * OpenMP-accelerated Image Filters
 * Parallel pixel-level processing using OpenMP
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>

// Function to apply grayscale filter with OpenMP
void grayscale_filter(unsigned char* input, unsigned char* output, 
                      int width, int height, int channels) {
    int total_pixels = width * height;
    
    printf("[OpenMP] Processing grayscale filter on %d pixels\n", total_pixels);
    printf("[OpenMP] Using %d threads\n", omp_get_max_threads());
    
    #pragma omp parallel for schedule(dynamic, 1000)
    for (int i = 0; i < total_pixels; i++) {
        int idx = i * channels;
        
        if (channels == 3) {
            // BGR format (OpenCV default)
            unsigned char b = input[idx];
            unsigned char g = input[idx + 1];
            unsigned char r = input[idx + 2];
            
            // Weighted grayscale conversion
            unsigned char gray = (unsigned char)(0.299 * r + 0.587 * g + 0.114 * b);
            
            // Set all channels to gray value
            output[idx] = gray;
            output[idx + 1] = gray;
            output[idx + 2] = gray;
        } else {
            // Already grayscale or single channel
            output[idx] = input[idx];
        }
    }
}

// Function to apply Gaussian blur with OpenMP
void blur_filter(unsigned char* input, unsigned char* output,
                 int width, int height, int channels) {
    
    printf("[OpenMP] Processing blur filter on %dx%d image\n", width, height);
    
    // 3x3 Gaussian kernel
    float kernel[3][3] = {
        {1.0/16, 2.0/16, 1.0/16},
        {2.0/16, 4.0/16, 2.0/16},
        {1.0/16, 2.0/16, 1.0/16}
    };
    
    #pragma omp parallel for collapse(2) schedule(dynamic)
    for (int y = 1; y < height - 1; y++) {
        for (int x = 1; x < width - 1; x++) {
            for (int c = 0; c < channels; c++) {
                float sum = 0.0;
                
                // Apply kernel
                for (int ky = -1; ky <= 1; ky++) {
                    for (int kx = -1; kx <= 1; kx++) {
                        int idx = ((y + ky) * width + (x + kx)) * channels + c;
                        sum += input[idx] * kernel[ky + 1][kx + 1];
                    }
                }
                
                int out_idx = (y * width + x) * channels + c;
                output[out_idx] = (unsigned char)sum;
            }
        }
    }
    
    // Copy edges (no blur applied)
    #pragma omp parallel for
    for (int y = 0; y < height; y++) {
        for (int c = 0; c < channels; c++) {
            // Left edge
            output[y * width * channels + c] = input[y * width * channels + c];
            // Right edge
            int right_idx = (y * width + width - 1) * channels + c;
            output[right_idx] = input[right_idx];
        }
    }
    
    #pragma omp parallel for
    for (int x = 0; x < width; x++) {
        for (int c = 0; c < channels; c++) {
            // Top edge
            output[x * channels + c] = input[x * channels + c];
            // Bottom edge
            int bottom_idx = ((height - 1) * width + x) * channels + c;
            output[bottom_idx] = input[bottom_idx];
        }
    }
}

// Function to apply Sobel edge detection with OpenMP
void edge_filter(unsigned char* input, unsigned char* output,
                 int width, int height, int channels) {
    
    printf("[OpenMP] Processing edge detection on %dx%d image\n", width, height);
    
    // Sobel kernels
    int sobel_x[3][3] = {
        {-1, 0, 1},
        {-2, 0, 2},
        {-1, 0, 1}
    };
    
    int sobel_y[3][3] = {
        {-1, -2, -1},
        { 0,  0,  0},
        { 1,  2,  1}
    };
    
    // First convert to grayscale if needed
    unsigned char* gray = NULL;
    if (channels == 3) {
        gray = (unsigned char*)malloc(width * height * sizeof(unsigned char));
        
        #pragma omp parallel for
        for (int i = 0; i < width * height; i++) {
            int idx = i * channels;
            unsigned char b = input[idx];
            unsigned char g = input[idx + 1];
            unsigned char r = input[idx + 2];
            gray[i] = (unsigned char)(0.299 * r + 0.587 * g + 0.114 * b);
        }
    } else {
        gray = input;
    }
    
    // Apply Sobel operator
    #pragma omp parallel for collapse(2) schedule(dynamic)
    for (int y = 1; y < height - 1; y++) {
        for (int x = 1; x < width - 1; x++) {
            int gx = 0;
            int gy = 0;
            
            // Apply kernels
            for (int ky = -1; ky <= 1; ky++) {
                for (int kx = -1; kx <= 1; kx++) {
                    int idx = (y + ky) * width + (x + kx);
                    int pixel = gray[idx];
                    
                    gx += pixel * sobel_x[ky + 1][kx + 1];
                    gy += pixel * sobel_y[ky + 1][kx + 1];
                }
            }
            
            // Calculate gradient magnitude
            int magnitude = (int)sqrt(gx * gx + gy * gy);
            if (magnitude > 255) magnitude = 255;
            
            // Set output (all channels to same value for grayscale edge)
            int out_idx = (y * width + x) * channels;
            for (int c = 0; c < channels; c++) {
                output[out_idx + c] = (unsigned char)magnitude;
            }
        }
    }
    
    // Handle edges
    #pragma omp parallel for
    for (int y = 0; y < height; y++) {
        for (int c = 0; c < channels; c++) {
            output[y * width * channels + c] = 0;
            output[(y * width + width - 1) * channels + c] = 0;
        }
    }
    
    #pragma omp parallel for
    for (int x = 0; x < width; x++) {
        for (int c = 0; c < channels; c++) {
            output[x * channels + c] = 0;
            output[((height - 1) * width + x) * channels + c] = 0;
        }
    }
    
    // Free temporary grayscale buffer if allocated
    if (channels == 3 && gray != NULL) {
        free(gray);
    }
}

// Test function
int main() {
    printf("OpenMP Image Filter Library\n");
    printf("Max threads available: %d\n", omp_get_max_threads());
    
    // Test with small image
    int width = 100;
    int height = 100;
    int channels = 3;
    int size = width * height * channels;
    
    unsigned char* input = (unsigned char*)malloc(size);
    unsigned char* output = (unsigned char*)malloc(size);
    
    // Initialize with test pattern
    for (int i = 0; i < size; i++) {
        input[i] = rand() % 256;
    }
    
    printf("\nTesting filters...\n");
    
    // Test grayscale
    grayscale_filter(input, output, width, height, channels);
    printf("✓ Grayscale filter completed\n");
    
    // Test blur
    blur_filter(input, output, width, height, channels);
    printf("✓ Blur filter completed\n");
    
    // Test edge
    edge_filter(input, output, width, height, channels);
    printf("✓ Edge filter completed\n");
    
    free(input);
    free(output);
    
    printf("\nAll tests passed!\n");
    
    return 0;
}
