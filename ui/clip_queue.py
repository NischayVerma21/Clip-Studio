
import streamlit as st
from pathlib import Path
import pyperclip

from core.storage import (
    load_library,
    update_video,
    delete_video,
    get_video_path,
)


def save_video_field(video_id, field):
    widget_key = f"{field}_{video_id}"
    value = st.session_state.get(widget_key, "")

    if field == "description":
        update_video(video_id, description=value)
    elif field == "hashtags":
        update_video(video_id, hashtags=value)


def copy_to_clipboard(text, label):
    try:
        pyperclip.copy(text)
        st.toast(f"{label} copied!")
    except Exception as error:
        st.error(f"Could not copy: {error}")


def render_video_card(video):
    video_id = video.get("id", "unknown")
    video_path = get_video_path(video)

    description = video.get("description", "")
    hashtags = video.get("hashtags", "")

    format_type = video.get("format", "Unknown")
    subtitle_language = video.get("subtitle_language", "None")
    start_timestamp = video.get("start_timestamp", "")
    end_timestamp = video.get("end_timestamp", "")
    created_at = video.get("created_at", "")

    with st.container(border=True):

        # Compact title
        source_title = video.get("source_title", "")
        clip_number = video.get("clip_number")
        if source_title and clip_number:
            st.markdown(f"**🎬 {source_title} · Clip #{clip_number}**")
        else:
            st.markdown(f"**🎬 {video_path.name}**")

        # Smaller video preview
        if video_path.exists():
            _, video_col, _ = st.columns([1, 3, 1])
            with video_col:
                st.video(str(video_path), width=220)
        else:
            st.error("Video file missing")

        # Compact metadata
        st.caption(
            f"{format_type} • {subtitle_language}"
        )

        if start_timestamp or end_timestamp:
            st.caption(f"✂️ {start_timestamp} → {end_timestamp}")

        if created_at:
            st.caption(f"📅 {created_at[:10]}")

        # Description + copy button
        description_key = f"description_{video_id}"

        if description_key not in st.session_state:
            st.session_state[description_key] = description

        description_col, copy_col = st.columns([5, 1])

        with description_col:
            st.markdown("**Description**")

        with copy_col:
            if st.button(
                "📋",
                key=f"copy_description_{video_id}",
                help="Copy description",
            ):
                copy_to_clipboard(
                    st.session_state.get(description_key, ""),
                    "Description",
                )

        st.text_area(
            "Description",
            key=description_key,
            height=90,
            placeholder="Write caption...",
            label_visibility="collapsed",
            on_change=save_video_field,
            args=(video_id, "description"),
        )

        # Hashtags + copy button
        hashtags_key = f"hashtags_{video_id}"

        if hashtags_key not in st.session_state:
            st.session_state[hashtags_key] = hashtags

        hashtag_col, hashtag_copy_col = st.columns([5, 1])

        with hashtag_col:
            st.markdown("**Hashtags**")

        with hashtag_copy_col:
            if st.button(
                "📋",
                key=f"copy_hashtags_{video_id}",
                help="Copy hashtags",
            ):
                copy_to_clipboard(
                    st.session_state.get(hashtags_key, ""),
                    "Hashtags",
                )

        st.text_area(
            "Hashtags",
            key=hashtags_key,
            height=65,
            placeholder="#reels #shorts #viral",
            label_visibility="collapsed",
            on_change=save_video_field,
            args=(video_id, "hashtags"),
        )

        # Download
        if video_path.exists():
            with open(video_path, "rb") as video_file:
                video_bytes = video_file.read()

            st.download_button(
                "⬇️ Download",
                data=video_bytes,
                file_name=video_path.name,
                mime="video/mp4",
                key=f"download_{video_id}",
                use_container_width=True,
            )

        # Delete
                # ====================================================
        # PERMANENT DELETE
        # ====================================================

        delete_state_key = f"confirm_delete_{video_id}"

        if not st.session_state.get(delete_state_key, False):

            if st.button(
                "🗑️ Delete Clip",
                key=f"delete_{video_id}",
                use_container_width=True,
            ):

                st.session_state[delete_state_key] = True
                st.rerun()

        else:

            st.warning(
                """
                **Permanently delete this clip?**

                This will remove:

                - The actual video file
                - Description and hashtags
                - Clip timestamps
                - Format and subtitle settings
                - All associated metadata from your library

                This action cannot be undone.
                """
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:

                if st.button(
                    "🗑️ Permanently Delete",
                    key=f"confirm_{video_id}",
                    type="primary",
                    use_container_width=True,
                ):

                    try:

                        success = delete_video(
                            video_id,
                            delete_file=True,
                        )

                        if success:

                            # Remove associated Streamlit state
                            st.session_state.pop(
                                description_key,
                                None,
                            )

                            st.session_state.pop(
                                hashtags_key,
                                None,
                            )

                            st.session_state.pop(
                                delete_state_key,
                                None,
                            )

                            st.toast(
                                "Clip and associated data permanently deleted."
                            )

                            st.rerun()

                        else:

                            st.error(
                                "Clip was not found in the library."
                            )

                    except Exception as error:

                        st.error(
                            f"Deletion failed: {error}"
                        )

            with cancel_col:

                if st.button(
                    "Cancel",
                    key=f"cancel_{video_id}",
                    use_container_width=True,
                ):

                    st.session_state[delete_state_key] = False
                    st.rerun()


def render_clip_queue():

    st.header("📚 My Video Library")

    library = load_library()

    if not library:
        st.info(
            "Your library is empty. "
            "Generate your first clip to see it here."
        )
        return

    st.caption(f"{len(library)} videos saved")

    # Three videos per page
    cards_per_page = 3
    total_pages = max(
        1,
        (len(library) + cards_per_page - 1) // cards_per_page
    )

    if "library_page" not in st.session_state:
        st.session_state.library_page = 0

    # Prevent page index from becoming invalid after deleting videos
    st.session_state.library_page = min(
        st.session_state.library_page,
        total_pages - 1,
    )

    # Navigation
    left_col, center_col, right_col = st.columns([1, 3, 1])

    with left_col:
        if st.button(
            "⬅️",
            disabled=st.session_state.library_page == 0,
            use_container_width=True,
        ):
            st.session_state.library_page -= 1
            st.rerun()

    with center_col:
        st.markdown(
            f"<div style='text-align:center'>"
            f"<b>Page {st.session_state.library_page + 1} "
            f"of {total_pages}</b>"
            f"</div>",
            unsafe_allow_html=True,
        )

    with right_col:
        if st.button(
            "➡️",
            disabled=st.session_state.library_page >= total_pages - 1,
            use_container_width=True,
        ):
            st.session_state.library_page += 1
            st.rerun()

    st.divider()

    # Select the 3 videos for the current page
    start_index = st.session_state.library_page * cards_per_page
    end_index = start_index + cards_per_page

    page_videos = library[start_index:end_index]

    # Display cards horizontally
    columns = st.columns(3, gap="small")

    for column, video in zip(columns, page_videos):
        with column:
            render_video_card(video)
