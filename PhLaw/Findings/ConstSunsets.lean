import PhLaw.Const
import PhLaw.Const.Sunsets

/-!
# Spent and transitory provisions of the Constitution

Each finding is a theorem about the model in `PhLaw.Const.Sunsets`, with `cite`s for the words
it rests on. The classification is judged from the wording alone, against the as-of date
2026-12-13. A rule is `spent` when the latest year in which the text lets it operate is before
2026. The text does not state the date of ratification. The model takes it to fall no later than
1987, because Art. XVIII Sec. 1 holds the first elections "under this Constitution" in May, 1987,
and Sec. 27 gives effect "upon its ratification". Months are rounded up to whole years. "The
first Congress" is taken to be the Congress of the Members first elected, who serve "until noon
of June 30, 1992". A section whose end is an event the text does not date is `live`. No fact
outside the text is used: not that an election was held, nor that a law was passed.
-/

namespace PhLaw.Findings.ConstSunsets
open PhLaw PhLaw.Const.Sunsets

/-! ### Dated or timed rules in Art. XVIII -/

cite sec1_elections : const.art18.sec1 says "shall be held on the second Monday of May, 1987"
cite sec1_local : const.art18.sec1 says "The first local elections shall be held on a date to be determined by the President"
cite sec2_term : const.art18.sec2 says "shall serve until noon of June 30, 1992"
cite sec2_first_elected : const.art18.sec2 says "The Senators, Members of the House of Representatives, and the local officials first elected under this Constitution shall serve until noon of June 30, 1992"
cite sec2_senators : const.art18.sec2 says "the first twelve obtaining the highest number of votes shall serve for six years and the remaining twelve for three years"
cite sec5_extended : const.art18.sec5 says "is, for purposes of synchronization of elections, hereby extended to noon of June 30, 1992"
cite sec5_elections : const.art18.sec5 says "shall be held on the second Monday of May, 1992"
cite sec12_year : const.art18.sec12 says "within one year after the ratification of this Constitution"
cite sec15_year : const.art18.sec15 says "shall continue in office for one year after the ratification of this Constitution"
cite sec23_five : const.art18.sec23 says "shall have five years from its ratification to comply on a graduated and proportionate basis with the minimum Filipino ownership requirement therein"
cite sec27_effect : const.art18.sec27 says "shall take effect immediately upon its ratification by a majority of the votes cast in a plebiscite held for the purpose"

/-- The model classifies all 27 sections of Art. XVIII, in order, and every classified
provision is one of the 311 provisions of the Constitution, once each. -/
theorem art18_classified :
    art18Entries.map (·.prov.id) =
      ["art18.sec1", "art18.sec2", "art18.sec3", "art18.sec4", "art18.sec5", "art18.sec6",
       "art18.sec7", "art18.sec8", "art18.sec9", "art18.sec10", "art18.sec11", "art18.sec12",
       "art18.sec13", "art18.sec14", "art18.sec15", "art18.sec16", "art18.sec17", "art18.sec18",
       "art18.sec19", "art18.sec20", "art18.sec21", "art18.sec22", "art18.sec23", "art18.sec24",
       "art18.sec25", "art18.sec26", "art18.sec27"] :=
  PhLaw.Const.Sunsets.art18_ids

theorem classified_in_constitution :
    entries.all (fun e => (allProvisions.map (·.text.val)).contains e.prov.text.val) = true :=
  PhLaw.Const.Sunsets.entries_in_constitution

theorem classified_unique :
    (entries.map (·.prov.text.val)).eraseDups.length = entries.length :=
  PhLaw.Const.Sunsets.entries_unique

/-- Every spent or partly-spent entry has an end year before 2026, and every live entry has
none. The end years are built from the constants of the model: ratification no later than 1987,
the first Members' terms ending in 1992, three-year House terms. -/
theorem end_years_before_as_of : entries.all endsOk = true :=
  PhLaw.Const.Sunsets.entries_end_ok

theorem period_one_year : afterRatification 1 = 1988 := PhLaw.Const.Sunsets.one_year_end

theorem period_five_years : afterRatification 5 = 1992 := PhLaw.Const.Sunsets.five_years_end

theorem art18_spent : (withStatus .spent art18Entries).length = 8 :=
  PhLaw.Const.Sunsets.art18_spent_count

theorem art18_partly : (withStatus .partlySpent art18Entries).length = 3 :=
  PhLaw.Const.Sunsets.art18_partly_count

theorem art18_live : (withStatus .live art18Entries).length = 16 :=
  PhLaw.Const.Sunsets.art18_live_count

/-- The spent provisions are exactly these, each with the latest year its rule can operate. -/
theorem spent_ids_years :
    (withStatus .spent entries).map (fun e => (e.prov.id, e.endYear)) =
      [("art18.sec1", some 1992), ("art18.sec2", some 1998), ("art18.sec5", some 1992),
       ("art18.sec7", some 1998), ("art18.sec12", some 1988), ("art18.sec15", some 1988),
       ("art18.sec20", some 1992), ("art18.sec23", some 1992), ("art10.sec19", some 1992),
       ("ordinance.sec4", some 1987)] :=
  PhLaw.Const.Sunsets.spent_ids_and_years

/-- The partly-spent provisions are exactly these, each with the latest year its spent part can
operate. -/
theorem partly_ids_years :
    (withStatus .partlySpent entries).map (fun e => (e.prov.id, e.endYear)) =
      [("art18.sec21", some 1988), ("art18.sec26", some 1988), ("art18.sec27", some 1987),
       ("art6.sec5", some 1998), ("art17.sec2", some 1992)] :=
  PhLaw.Const.Sunsets.partly_ids_and_years

/-- The live provisions are exactly these. -/
theorem live_ids_list :
    (withStatus .live entries).map (·.prov.id) =
      ["art18.sec3", "art18.sec4", "art18.sec6", "art18.sec8", "art18.sec9", "art18.sec10",
       "art18.sec11", "art18.sec13", "art18.sec14", "art18.sec16", "art18.sec17", "art18.sec18",
       "art18.sec19", "art18.sec22", "art18.sec24", "art18.sec25", "art4.sec1", "art5.sec2",
       "art8.sec8", "art9B.sec1", "art9C.sec1", "art9D.sec1", "art11.sec4", "art11.sec7",
       "art12.sec20", "art13.sec17", "art14.sec7", "ordinance.sec1"] :=
  PhLaw.Const.Sunsets.live_ids

/-! ### Rules spent through another section -/

cite sec7_seats : const.art18.sec7 says "the seats reserved for sectoral representation in paragraph (2), Section 5 of Article VI of this Constitution"
cite sec20_first_congress : const.art18.sec20 says "The first Congress shall give priority to the determination of the period for the full implementation of free public secondary education"
cite art6_sec5_terms : const.art6.sec5 says "For three consecutive terms after the ratification of this Constitution, one-half of the seats allocated to party-list representatives shall be filled"
cite art6_sec7_term : const.art6.sec7 says "for a term of three years"
cite art10_sec19_first : const.art10.sec19 says "The first Congress elected under this Constitution shall, within eighteen months from the time of organization of both Houses, pass the organic acts for the autonomous regions in Muslim Mindanao and the Cordilleras."
cite ordinance_sec4_effect : const.ordinance.sec4 says "shall be submitted to a plebiscite simultaneously with such Constitution, and shall take effect upon its ratification by a majority of the votes cast in such plebiscite"

/-- The third term after ratification ends in 1998: the first term ends in 1992 and two
three-year House terms follow. -/
theorem sectoral_seats_end : sectoralEndYear = 1998 := PhLaw.Const.Sunsets.sectoral_end_year

/-! ### Sections with a spent part and a rule that stays -/

cite sec21_year : const.art18.sec21 says "No transfer or disposition of such lands or real rights shall be allowed until after the lapse of one year from the ratification of this Constitution."
cite sec21_rule : const.art18.sec21 says "The Congress shall provide efficacious procedures and adequate remedies for the reversion to the State of all lands of the public domain"
cite sec25_date : const.art18.sec25 says "After the expiration in 1991 of the Agreement between the Republic of the Philippines and the United States of America concerning military bases"
cite sec25_rule : const.art18.sec25 says "foreign military bases, troops, or facilities shall not be allowed in the Philippines except under a treaty duly concurred in by the Senate"
cite sec26_six_months : const.art18.sec26 says "For orders issued before the ratification of this Constitution, the corresponding judicial action or proceeding shall be filed within six months from its ratification."
cite sec26_months : const.art18.sec26 says "shall remain operative for not more than eighteen months after the ratification of this Constitution. However, in the national interest, as certified by the President, the Congress may extend such period."
cite sec27_supersede : const.art18.sec27 says "shall supersede all previous Constitutions"
cite art17_sec2_five : const.art17.sec2 says "No amendment under this section shall be authorized within five years following the ratification of this Constitution"
cite art17_sec2_often : const.art17.sec2 says "nor oftener than once every five years thereafter"

theorem partly_count_all : (withStatus .partlySpent entries).length = 5 :=
  PhLaw.Const.Sunsets.partly_count

/-! ### Sections kept live because the end is an undated event -/

cite sec6_until : const.art18.sec6 says "until the first Congress is convened"
cite sec8_until : const.art18.sec8 says "Until otherwise provided by the Congress"
cite sec17_until : const.art18.sec17 says "Until the Congress provides otherwise"
cite sec18_earliest : const.art18.sec18 says "At the earliest possible time"
cite sec22_earliest : const.art18.sec22 says "At the earliest possible time"
cite sec13_practicable : const.art18.sec13 says "shall be determined by the Supreme Court as soon as practicable"
cite art8_sec8_first : const.art8.sec8 says "Of the Members first appointed, the representative of the Integrated Bar shall serve for four years"
cite art9b_sec1_first : const.art9B.sec1 says "Of those first appointed, the Chairman shall hold office for seven years, a Commissioner for five years, and another Commissioner for three years, without reappointment."
cite art9c_sec1_first : const.art9C.sec1 says "Of those first appointed, three Members shall hold office for seven years, two Members for five years, and the last Members for three years, without reappointment."
cite art9d_sec1_first : const.art9D.sec1 says "Of those first appointed, the Chairman shall hold office for seven years, one Commissioner for five years, and the other Commissioner for three years, without reappointment."

theorem live_count_all : (withStatus .live entries).length = 28 := PhLaw.Const.Sunsets.live_count

/-! ### Words -/

/-- The whole Constitution has 25059 words (a word is a run of bytes other than space and line
feed). -/
theorem constitution_words : totalWords = 25059 := PhLaw.Const.Sunsets.total_words

/-- The provisions classified `spent` have 475 words. -/
theorem spent_words_count : spentWords = 475 := PhLaw.Const.Sunsets.spent_words

/-- The provisions classified `partly-spent` have 641 words. -/
theorem partly_words_count : partlyWords = 560 := PhLaw.Const.Sunsets.partly_words

/-- The spent words are 475 of 25059, which is 1 per cent rounded down. -/
theorem spent_share_floor_percent : spentWords * 100 / totalWords = 1 :=
  PhLaw.Const.Sunsets.spent_share_percent

/-- In basis points rounded down: 189, so 1.89 per cent. -/
theorem spent_share_bp : spentWords * 10000 / totalWords = 189 :=
  PhLaw.Const.Sunsets.spent_share_basis_points

/-- Counting the partly-spent sections in full, the share is at most 4 per cent rounded down. -/
theorem spent_or_partly_share_floor_percent :
    (spentWords + partlyWords) * 100 / totalWords = 4 :=
  PhLaw.Const.Sunsets.spent_or_partly_share_percent

end PhLaw.Findings.ConstSunsets
