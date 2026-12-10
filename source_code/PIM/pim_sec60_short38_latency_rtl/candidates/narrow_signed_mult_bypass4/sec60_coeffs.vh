// Canonical max-8 coefficients, copied exactly from the selected short38 RTL.
// coefficients.json SHA256: 0d7768264f7b307c6bba9ae538cba3df8929edbc1448538f409ba6864b8fc1aa
// DATA[2*k]=(a,+b); DATA[2*k+1]=(a,-b).
// Include inside each module; no guard because the functions are module-local.

function integer sec60_anchor_a;
  input integer anchor;
  begin
    case (anchor)
      0: sec60_anchor_a = 1;
      1: sec60_anchor_a = 1;
      2: sec60_anchor_a = 2;
      3: sec60_anchor_a = 1;
      4: sec60_anchor_a = 3;
      5: sec60_anchor_a = 1;
      6: sec60_anchor_a = 2;
      7: sec60_anchor_a = 3;
      8: sec60_anchor_a = 4;
      9: sec60_anchor_a = 1;
      10: sec60_anchor_a = 5;
      11: sec60_anchor_a = 1;
      12: sec60_anchor_a = 2;
      13: sec60_anchor_a = 3;
      14: sec60_anchor_a = 4;
      15: sec60_anchor_a = 5;
      16: sec60_anchor_a = 6;
      17: sec60_anchor_a = 1;
      18: sec60_anchor_a = 7;
      19: sec60_anchor_a = 1;
      20: sec60_anchor_a = 2;
      21: sec60_anchor_a = 4;
      22: sec60_anchor_a = 5;
      23: sec60_anchor_a = 7;
      24: sec60_anchor_a = 8;
      25: sec60_anchor_a = 3;
      26: sec60_anchor_a = 4;
      27: sec60_anchor_a = 7;
      28: sec60_anchor_a = 8;
      29: sec60_anchor_a = 5;
      default: sec60_anchor_a = 0;
    endcase
  end
endfunction

function integer sec60_anchor_b;
  input integer anchor;
  begin
    case (anchor)
      0: sec60_anchor_b = 1;
      1: sec60_anchor_b = 2;
      2: sec60_anchor_b = 1;
      3: sec60_anchor_b = 3;
      4: sec60_anchor_b = 1;
      5: sec60_anchor_b = 4;
      6: sec60_anchor_b = 3;
      7: sec60_anchor_b = 2;
      8: sec60_anchor_b = 1;
      9: sec60_anchor_b = 5;
      10: sec60_anchor_b = 1;
      11: sec60_anchor_b = 6;
      12: sec60_anchor_b = 5;
      13: sec60_anchor_b = 4;
      14: sec60_anchor_b = 3;
      15: sec60_anchor_b = 2;
      16: sec60_anchor_b = 1;
      17: sec60_anchor_b = 7;
      18: sec60_anchor_b = 1;
      19: sec60_anchor_b = 8;
      20: sec60_anchor_b = 7;
      21: sec60_anchor_b = 5;
      22: sec60_anchor_b = 4;
      23: sec60_anchor_b = 2;
      24: sec60_anchor_b = 1;
      25: sec60_anchor_b = 8;
      26: sec60_anchor_b = 7;
      27: sec60_anchor_b = 4;
      28: sec60_anchor_b = 3;
      29: sec60_anchor_b = 8;
      default: sec60_anchor_b = 0;
    endcase
  end
endfunction
