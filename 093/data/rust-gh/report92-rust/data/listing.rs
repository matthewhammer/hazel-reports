// the first run with a DCG
let tb = Instant::now();
let chunks = lt::chunk_input(&lt::sticky_input(&st.raw), st.k);
let total = chunks.len() as u64;
let dlevel = lt::demand_level(parse_demand(if min { "one" } else { demand }), total, k).unwrap_or(0);
let head = within_space(&sym!(inputList), || cell(sym!(inputHead), list::from_iter(chunks)));
let tree = thunk(sym!(LevelTreeFromList), tree_body, head.clone());
let sorted = within_space(&sym!(mergeSort), || lt::balanced_chunk_sort_by(&head, k, nat_le));
let min_t = thunk(sym!(MinTree), |t: &Thunk<Option<lt::Tree<InChunk<u64>>>>| force(t).and_then(|t| min_body(&t)), tree.clone());
let out_tree = thunk(sym!(OutTree), out_tree_body, (sorted.clone(), demand.to_string(), total, k));
let (delems, mut ok) = if min {
    let m = force(&min_t);
    (1, m == Some(pm) && ptm == Some(pm))
} else {
    let t0 = force(&out_tree);
    let _ = us(tb);
    let out0 = lt::chunk_tree_vals(&t0);
    let ok0 = !out0.is_empty() && out0[..] == plain_sorted[..out0.len()] && pts == plain_sorted && lazy_out == out0;
    (out0.len(), ok0)
};
let build = us(tb);
