approve-unsafe:  # Unsafe, may cause infinite loop
	until pytest; do approve; done
