# MIT-licensed excerpt from iamxjy/BOAD-SWE-Agent commit a32a4f8e0d2130dddb9c7fe7fb068e3d8d50e6fc.
# See UPSTREAM_LICENSE for original and BOAD modification notices.
def choose_subagent_tools(self, exp_num: int) -> List[Tool]:
    """Sample <subagent_tool_count> tools from the archive using UCB sampling."""
    chosen: list[Tool] = []
    p_new = self.new_tool_theta / (self.new_tool_theta + len(self.subagent_archive))

    # Create subagents sequentially
    for _ in range(self.subagent_tool_count):
        rand_val = self.rng.random()
        if rand_val < p_new:
            print(f"Creating a new subagent... p_new: {rand_val} < {p_new}")
            try:
                # import ipdb; ipdb.set_trace()
                new_tool = self.subagent_generator.generate_new_tool(tool_archive=self.subagent_archive, exp_num=exp_num)
                chosen.append(new_tool)
                print(f"   Created new subagent: {new_tool.name}")
                self.subagent_archive.add_tool(new_tool)
            except Exception as e:
                print(f"   Failed to create tool: {e}")
                # This slot will be filled from archive instead

    # Warmup newly created subagents in parallel
    if chosen and self.warmup_iterations > 0:
        print(f"🔥 Warming up {len(chosen)} subagents in parallel...")
        with ThreadPoolExecutor(max_workers=min(len(chosen), 16)) as executor:
            # Submit warmup tasks
            future_to_tool = {
                executor.submit(self.warmup_engine.run, tool, self.instances_config, self.template_dir / "agent.yaml", self.template_dir / "subagent.yaml"): tool
                for tool in chosen
            }
            for future in as_completed(future_to_tool):
                tool = future_to_tool[future]
                try:
                    warmed_tool = future.result()
                    print(f"   ✅ Warmup completed for: {warmed_tool.name}")
                except Exception as e:
                    print(f"   Failed to warmup {tool.name}: {e}")
                    # Tool remains in archive but warmup failed

    # Sample remaining tools from archive
    remaining_count = self.subagent_tool_count - len(chosen)
    if remaining_count > 0:
        print(f"Sampling {remaining_count} tools from the archive")
        archive_tools = self.subagent_archive.sample(remaining_count, self.rng)
        chosen += archive_tools
    
    print(f"Final subagent tool selection: {[t.name for t in chosen]}")
    return chosen
