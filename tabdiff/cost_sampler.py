import numpy as np
import torch
import argparse
import pickle
import os

def generate_costs(num_data_values, num_columns, base_cost, amplitude, frequency):
    """
    Generates a list of sinusoidal cost tensors, each of length num_data_values + 1.
    The last entry in each tensor is 0.0, reserved for the [MASK] token.
    
    Args:
        num_data_values (int): The number of *actual data* values (e.g., 200).
        num_columns (int): The number of categorical features (e.g., 2).
        base_cost (float): The "DC offset" or average cost.
        amplitude (float): The height of the cost variation.
        frequency (float): The number of full waves across the values.

    Returns:
        list: A list of torch.Tensors, e.g., [tensor_col_1, tensor_col_2]
    """
    cost_arrays_list = []
    
    # --- MODIFIED: Generate sine wave for DATA values ---
    # Create the 'x-axis' for the sine wave (from 0 to 2*pi)
    x = np.linspace(0, 2 * np.pi * frequency, num_data_values)

    print(f"Generating {num_columns} cost arrays...")
    print(f"  Data values per column: {num_data_values}")
    print(f"  Total vector length (with MASK): {num_data_values + 1}")
    
    for i in range(num_columns):
        # Add a random phase shift so each column is different
        phase_shift = np.random.rand() * 2 * np.pi
        
        # Calculate the sine wave for the data
        sin_wave = amplitude * np.sin(x + phase_shift)
        
        # Add the base cost to create the final cost vector
        data_costs = base_cost + sin_wave
        
        # Clip at a small positive value
        data_costs = np.maximum(data_costs, 0.01)
        
        # --- NEW: Create final tensor and add MASK cost ---
        
        # 1. Create a new, empty tensor of the correct total size (e.g., 201)
        final_costs = np.zeros(num_data_values + 1)
        
        # 2. Copy the sine wave costs into the first N spots (0 to 199)
        final_costs[:num_data_values] = data_costs
        
        # 3. Set the LAST value (at index 200) to 0.0 for the MASK token
        final_costs[-1] = 0.0
        
        # --- END OF NEW ---

        # Convert to a torch tensor and add to our list
        cost_tensor = torch.tensor(final_costs, dtype=torch.float32)
        cost_arrays_list.append(cost_tensor)
        
    return cost_arrays_list

def main():
    parser = argparse.ArgumentParser(description="Generate Sinusoidal Cost Arrays (with MASK support)")
    
    parser.add_argument('--num_columns', type=int, default=2,
                        help='Number of categorical columns.')
    
    # --- MODIFIED: Clarified help text ---
    parser.add_argument('--num_values', type=int, default=200,
                        help='Number of *actual data* values per column (e.g., 200). The script will add 1 for the MASK token.')
    
    # Parameters for the sine wave
    parser.add_argument('--base_cost', type=float, default=1.0,
                        help='The base cost (DC offset) of the wave.')
    parser.add_argument('--amplitude', type=float, default=0.5,
                        help='Amplitude of the sine wave. (Max cost = base + amp)')
    parser.add_argument('--frequency', type=float, default=4.0,
                        help='Number of full sine waves across the data values.')
    
    # Output file
    parser.add_argument('--output_file', type=str, default='costs.pkl',
                        help='Path to save the pickled list of cost tensors.')
    
    # Optional plotting
    parser.add_argument('--plot', action='store_true',
                        help='If set, saves a .png plot of the generated costs.')

    args = parser.parse_args()

    # --- Check for sensible inputs ---
    if args.amplitude > args.base_cost:
        print(f"Warning: Amplitude ({args.amplitude}) is larger than Base Cost ({args.base_cost}).")
        print("This will result in many costs being clipped to 0.01.")

    # --- Generate the costs ---
    cost_arrays_list = generate_costs(
        args.num_values, # This is num_data_values (e.g., 200)
        args.num_columns,
        args.base_cost,
        args.amplitude,
        args.frequency
    )
    
    # --- Save the costs to a file ---
    with open(args.output_file, 'wb') as f:
        pickle.dump(cost_arrays_list, f)
        
    print(f"\nSuccessfully saved {len(cost_arrays_list)} cost arrays to {args.output_file}")
    
    # --- MODIFIED: Print correct shape (e.g., 201) ---
    print(f"  Column 1 shape: {cost_arrays_list[0].shape}") 
    print(f"  Column 1 avg cost (incl. MASK): {cost_arrays_list[0].mean():.2f}")

    # --- Plot the results (optional) ---
    if args.plot:
        try:
            import matplotlib.pyplot as plt
            
            plt.figure(figsize=(12, 6))
            for i, costs in enumerate(cost_arrays_list):
                plt.plot(costs.numpy(), label=f'Column {i} Costs', marker='.', markersize=4, linestyle='-')
            
            plt.title(f'Generated Costs (Base={args.base_cost}, Amp={args.amplitude}, Freq={args.frequency})')
            
            # --- MODIFIED: Correct x-axis label ---
            plt.xlabel(f'Category Index (0...{args.num_values - 1} = data; {args.num_values} = MASK)')
            plt.ylabel('Cost')
            plt.legend()
            plt.grid(True)
            
            plot_filename = os.path.splitext(args.output_file)[0] + '.png'
            plt.savefig(plot_filename)
            print(f"Saved plot to {plot_filename}")

        except ImportError:
            print("\nWarning: `matplotlib` not found. Cannot save plot.")
            print("Please run `pip install matplotlib` to enable plotting.")

if __name__ == '__main__':
    main()

