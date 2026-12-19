import unittest

from luna.clipper.text_boundaries import (
    boundary_flags,
    has_weak_opening,
    is_backchannel_segment,
    refine_clip_segment_bounds,
)


def seg(start, end, text):
    return {"start": float(start), "end": float(end), "text": text}


class TestBoundaryV2(unittest.TestCase):
    def test_backchannel_masks_payoff_sedangkan(self):
        segments = [
            seg(0, 6, "Gaji UMR ya? Kalau lima juta jangan investasi dulu."),
            seg(6, 12, "Sisa satu dua juta diinvest ke bitcoin pun cuma jadi segitu."),
            seg(12, 15, "It's not money gitu."),
            seg(15.1, 15.4, "Iya."),
            seg(15.5, 17.5, "Sedangkan kalau lu bisa"),
            seg(20.2, 23.0, "invest di yourself, lu naikin income lu."),
            seg(23.1, 29.0, "Lu beli kelas, ikut event, networking dan sebagainya."),
        ]
        first, last = refine_clip_segment_bounds(
            segments, 0, 2, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertEqual(first, 0)
        self.assertGreaterEqual(last, 5)
        self.assertIn("invest di yourself", segments[last]["text"])

    def test_backchannel_stack_before_doom_spending_marker(self):
        segments = [
            seg(0, 8, "Ngejar rumah satu miliar pakai gaji UMR itu enggak masuk akal."),
            seg(8, 16, "Kalau tujuan terlalu sulit dicapai, manusia pasti nyerah duluan."),
            seg(16.1, 16.5, "Iya."),
            seg(16.5, 16.7, "Gitu."),
            seg(16.7, 21, "Ngapain saya mengejar sesuatu yang sulit dicapai."),
            seg(21, 27, "Nah itu dia akhirnya ada istilah doom spending."),
            seg(27, 34, "Merasa lebih baik senang sekarang daripada mengejar masa depan."),
        ]
        _, last = refine_clip_segment_bounds(
            segments, 0, 1, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertGreaterEqual(last, 5)

    def test_long_gap_continuation_not_vetoed(self):
        segments = [
            seg(0, 8, "If America fires every hard-working individual, GDP collapses."),
            seg(8, 14, "So theoretically it is such a nice idea that is you know uh"),
            seg(15.0, 21, "you know propagated by the AI CEOs, we replace all human labor."),
            seg(21, 26, "valuation equal to all human labor, right?"),
        ]
        _, last = refine_clip_segment_bounds(
            segments, 0, 1, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertGreaterEqual(last, 2)

    def test_setup_phrase_extends_to_punchline(self):
        segments = [
            seg(0, 9, "If you pursue this journey at scale, you are going to be lonely."),
            seg(9, 15, "I had to make sure they had their money at the end of the week."),
            seg(15, 16, "And like I'm not even joking."),
            seg(16, 18, "I'm balding because of it."),
            seg(19, 25, "But we started figuring out how to move accordingly."),
        ]
        _, last = refine_clip_segment_bounds(
            segments, 0, 2, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertEqual(last, 3)

    def test_weak_opening_lowercase_after_long_pause(self):
        self.assertTrue(
            has_weak_opening("terlalu di sini tuh terlalu", "Orang tuh", 0.59)
        )
        self.assertTrue(is_backchannel_segment("Hmm."))
        segments = [
            seg(0, 4, "Orang tuh"),
            seg(4.6, 7, "terlalu di sini tuh terlalu"),
            seg(7.6, 12, "ya kalau lu pintar dikit lu jadi top langsung."),
            seg(12.1, 18, "The competition is so low, itu kesempatan besar buat kita."),
            seg(18.1, 25, "Makanya mulai sekarang sebelum orang lain sadar."),
        ]
        first, _ = refine_clip_segment_bounds(
            segments, 1, 4, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertEqual(first, 0)

    def test_backchannel_opening_dropped(self):
        segments = [
            seg(0, 1, "Hmm."),
            seg(1, 8, "Kalau lu invest Bitcoin satu hari setelah gajian ada chance besar."),
            seg(8, 15, "Data historisnya menunjukkan return yang konsisten tiap siklus."),
            seg(15, 22, "Tapi tetap harus pakai uang dingin, bukan uang kebutuhan."),
        ]
        first, _ = refine_clip_segment_bounds(
            segments, 0, 3, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertEqual(first, 1)

    def test_trailing_backchannel_trimmed_before_new_topic(self):
        segments = [
            seg(0, 9, "Kuncinya bukan gaji besar, tapi konsistensi nabung tiap bulan."),
            seg(9, 17, "Sepuluh ribu sehari pun kalau rutin hasilnya kerasa setahun."),
            seg(17.1, 17.5, "Iya."),
            seg(18, 25, "Oke sekarang kita bahas topik berikutnya soal properti."),
        ]
        _, last = refine_clip_segment_bounds(
            segments, 0, 2, min_s=10, target_max_s=70, soft_max_s=78, hard_max_s=90
        )
        self.assertEqual(last, 1)
        self.assertEqual(boundary_flags(segments, 0, last), [])

    def test_completeness_may_pass_soft_max_to_hard_cap(self):
        segments = [seg(i * 10, (i + 1) * 10, f"Bagian cerita nomor {i} berjalan terus.") for i in range(7)]
        segments.append(seg(70, 76, "Tapi ternyata hasilnya beda jauh dari dugaan awal."))
        segments.append(seg(76, 84, "Karena itu strateginya harus diubah total mulai sekarang."))
        _, last = refine_clip_segment_bounds(
            segments, 0, 6, min_s=15, target_max_s=60, soft_max_s=75, hard_max_s=90
        )
        self.assertEqual(last, 8)

    def test_boundary_flags_report_truncation(self):
        segments = [
            seg(0, 8, "Gaji kecil jangan investasi dulu, fokus naikkan income."),
            seg(8, 15, "It's not money gitu."),
            seg(15.1, 15.4, "Iya."),
            seg(15.5, 20, "Sedangkan kalau lu bisa invest di yourself hasilnya beda."),
        ]
        flags = boundary_flags(segments, 0, 1)
        self.assertIn("continuation_ahead", flags)


if __name__ == "__main__":
    unittest.main()
