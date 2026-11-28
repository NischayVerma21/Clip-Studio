
import streamlit as st
from pathlib import Path
import shutil

from core.downloader import (
    get_video_info,
    download_video_section,
)

from core.timestamps import validate_clip_timestamps

from core.formatter import format_video_multiple

from core.subtitles import get_final_video

from core.storage import (
    add_video,
    get_next_clip_number,
    sanitize_filename,
    PROJECT_DIR,
)


def render_input_panel():

    st.header("🎬 Create Your Clip")

    # ========================================================
    # PROCESSING LOCK
    # ========================================================

    if "processing_clip" not in st.session_state:
        st.session_state.processing_clip = False

    if "final_videos" not in st.session_state:
        st.session_state.final_videos = []

    # ========================================================
    # INPUT FORM
    # ========================================================

    with st.form("clip_creation_form"):

        video_url = st.text_input(
            "Video URL",
            placeholder="Paste YouTube video URL here...",
            key="video_url",
        )

        st.subheader("✂️ Select Timeline")

        col1, col2 = st.columns(2)

        with col1:
            start_timestamp = st.text_input(
                "Start Time",
                value="00:00:00",
                placeholder="HH:MM:SS",
                key="clip_start",
            )

        with col2:
            end_timestamp = st.text_input(
                "End Time",
                value="00:00:30",
                placeholder="HH:MM:SS",
                key="clip_end",
            )

        st.caption(
            "Formats supported: HH:MM:SS, MM:SS, or seconds."
        )

        # ====================================================
        # VIDEO FORMAT
        # ====================================================

        st.subheader("📐 Video Format")

        format_type = st.radio(
            "Choose your output format:",
            options=["9:16", "16:9"],
            format_func=lambda option: {
                "9:16": "📱 Vertical (Reels / Shorts)",
                "16:9": "🖥️ Horizontal (YouTube)",
            }[option],
            horizontal=True,
            key="format_type",
        )

        # ====================================================
        # SUBTITLES
        # ====================================================

        st.subheader("💬 Subtitles")

        subtitle_language = st.radio(
            "Choose subtitle language:",
            options=["None", "Hindi", "English"],
            format_func=lambda option: {
                "None": "🚫 None",
                "Hindi": "🇮🇳 Hindi",
                "English": "🇬🇧 English",
            }[option],
            horizontal=True,
            key="subtitle_language",
        )

        # ====================================================
        # GENERATE BUTTON
        # ====================================================

        generate_clip = st.form_submit_button(
            "🎬 Generate Final Clip",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.processing_clip,
        )

    # ========================================================
    # GENERATION PROCESS
    # ========================================================

    if generate_clip:

        if st.session_state.processing_clip:

            st.warning(
                "A clip is already being processed. Please wait."
            )

        else:

            st.session_state.processing_clip = True
            st.session_state.final_videos = []

            # Track intermediate files for cleanup
            intermediate_files = []

            try:

                # ====================================================
                # VALIDATE INPUTS
                # ====================================================

                if not video_url.strip():

                    st.error("Please enter a video URL.")

                else:

                    validate_clip_timestamps(
                        start_timestamp,
                        end_timestamp,
                    )

                    # ====================================================
                    # PROCESSING STATUS
                    # ====================================================

                    with st.status(
                        "Preparing your clip...",
                        expanded=True,
                    ) as processing_status:

                        # ------------------------------------------------
                        # FETCH VIDEO INFORMATION
                        # ------------------------------------------------

                        processing_status.update(
                            label="Fetching video information...",
                            state="running",
                        )

                        video_info = get_video_info(video_url)

                        st.session_state.video_info = video_info

                        # =================================================
                        # GET SOURCE TITLE AND ID
                        # =================================================

                        source_title = video_info.get(
                            "title",
                            "Untitled Video",
                        )

                        source_video_id = video_info.get(
                            "id",
                            video_url,
                        )

                        safe_title = sanitize_filename(
                            source_title
                        )

                        # ------------------------------------------------
                        # ALLOCATE CLIP NUMBER
                        # ------------------------------------------------

                        clip_number = get_next_clip_number(
                            source_video_id
                        )

                        st.caption(
                            f"Source: {source_title}"
                        )

                        st.caption(
                            f"Creating Clip #{clip_number}"
                        )

                        # ------------------------------------------------
                        # DOWNLOAD SELECTED SECTION
                        # ------------------------------------------------

                        processing_status.update(
                            label="Downloading selected section...",
                            state="running",
                        )

                        downloaded_clip = download_video_section(
                            video_url,
                            start_timestamp,
                            end_timestamp,
                        )

                        # ------------------------------------------------
                        # SAVE ORIGINAL CLIP INTERNALLY
                        # ------------------------------------------------

                        clips_folder = PROJECT_DIR / "clips"

                        clips_folder.mkdir(
                            parents=True,
                            exist_ok=True,
                        )

                        safe_start = start_timestamp.replace(
                            ":",
                            "-",
                        )

                        safe_end = end_timestamp.replace(
                            ":",
                            "-",
                        )

                        clip_filename = (
                            f"{safe_title}_{clip_number}_"
                            f"{safe_start}_{safe_end}_clip.mp4"
                        )

                        extracted_clip_path = (
                            clips_folder / clip_filename
                        )

                        shutil.copy2(
                            downloaded_clip,
                            extracted_clip_path,
                        )

                        # Track this intermediate file
                        intermediate_files.append(
                            extracted_clip_path
                        )

                        # ------------------------------------------------
                        # FORMAT VIDEO
                        # ------------------------------------------------

                        processing_status.update(
                            label=f"Formatting video to {format_type}...",
                            state="running",
                        )

                        formatted_videos = format_video_multiple(
                            input_path=str(extracted_clip_path),
                            format_type=format_type,
                        )

                        # Track formatted files
                        for formatted_video in formatted_videos:

                            intermediate_files.append(
                                Path(formatted_video)
                            )

                        # ------------------------------------------------
                        # GENERATE FINAL OUTPUT
                        # ------------------------------------------------

                        final_videos = []

                        for formatted_video in formatted_videos:

                            formatted_video = Path(
                                formatted_video
                            )

                            # ------------------------------------------
                            # NO SUBTITLES
                            # ------------------------------------------

                            if subtitle_language == "None":

                                processing_status.update(
                                    label="Preparing final video...",
                                    state="running",
                                )

                                final_video = formatted_video

                            # ------------------------------------------
                            # SUBTITLE GENERATION
                            # ------------------------------------------

                            else:

                                processing_status.update(
                                    label=(
                                        f"Generating "
                                        f"{subtitle_language} subtitles..."
                                    ),
                                    state="running",
                                )

                                final_video = get_final_video(
                                    clean_video_path=str(
                                        formatted_video
                                    ),
                                    aspect_ratio=format_type,
                                    subtitles_enabled=True,
                                    subtitle_language=subtitle_language,
                                )

                            final_video = Path(final_video)

                            final_videos.append(
                                str(final_video)
                            )

                            # ==========================================
                            # SAVE VIDEO TO PERSISTENT LIBRARY
                            # ==========================================

                            add_video(
                                video_path=final_video,
                                video_url=video_url,
                                start_timestamp=start_timestamp,
                                end_timestamp=end_timestamp,
                                format_type=format_type,
                                subtitle_language=subtitle_language,
                                source_title=source_title,
                                source_video_id=source_video_id,
                                clip_number=clip_number,
                            )

                        # ------------------------------------------------
                        # CLEAN UP INTERMEDIATE FILES
                        # ------------------------------------------------

                        final_video_paths = {
                            Path(path).resolve()
                            for path in final_videos
                        }

                        clips_directory = (
                            PROJECT_DIR / "clips"
                        ).resolve()

                        for intermediate_file in intermediate_files:

                            intermediate_file = (
                                intermediate_file.resolve()
                            )

                            # Never delete a final output
                            if intermediate_file in final_video_paths:
                                continue

                            # Only delete files inside clips/
                            if (
                                clips_directory
                                in intermediate_file.parents
                            ):

                                if intermediate_file.is_file():

                                    try:

                                        intermediate_file.unlink()

                                    except OSError as cleanup_error:

                                        st.warning(
                                            "Could not remove "
                                            f"intermediate file: "
                                            f"{intermediate_file.name}. "
                                            f"{cleanup_error}"
                                        )

                        # ------------------------------------------------
                        # SAVE FINAL VIDEO REFERENCES
                        # ------------------------------------------------

                        st.session_state.final_videos = final_videos

                        st.session_state.last_clip_settings = {
                            "video_url": video_url,
                            "start": start_timestamp,
                            "end": end_timestamp,
                            "format": format_type,
                            "subtitles": subtitle_language,
                            "source_title": source_title,
                            "clip_number": clip_number,
                        }

                        processing_status.update(
                            label="Clip generation completed!",
                            state="complete",
                            expanded=False,
                        )

                    st.success(
                        f"🎉 Clip #{clip_number} from "
                        f"'{source_title}' is ready!"
                    )

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )

            finally:

                st.session_state.processing_clip = False

    return video_url, generate_clip
